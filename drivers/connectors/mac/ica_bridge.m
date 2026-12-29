// Scannerpedia's Image Capture connector for macOS (first written for Timeline
// Negative Scanner).
//
// It drives the scanner through Apple's ImageCaptureCore and the scanner's own
// Image Capture (ICA) driver, which Epson installs for every Mac film scanner.
// One JSON request arrives on stdin; JSON events leave on stdout, one per line:
//   {"event":"progress","fraction":f,"message":m[,"detail":d]}
//   {"event":"rows","path":p,"width":w,"height":h,"rows":n,"region_inches":[l,t,r,b]}
//   {"event":"result","data":{...}}  or  {"event":"error","message":m[,"code":c]}
// Commands: list, capabilities, scan. "unit" picks the film (transparency) unit,
// the default, or the flatbed. Regions are inches (left, top, right, bottom) in
// the chosen unit's own area.
//
// With "trace_path" in the request, what the scanner's driver reported and what
// came back (devices, functional units, resolutions, bit depths, areas, what was
// asked for and accepted, every callback and error with its domain and code,
// timings, the levels of what arrived) is appended to that file as JSON lines,
// each flushed as it happens, so a hang or a crash still leaves the file up to
// its last step, so a caller can keep it with a problem report. It holds no paths
// from the request and no picture data. The assumptions this bridge makes from
// the V600 are written as "assumption" lines, so a trace from another model
// shows where it differed.
//
// Why ImageCaptureCore and not TWAIN: Apple's TWAIN still loads on macOS 26,
// but Epson Scan 2's TWAIN source does not offer its film unit to other apps
// (measured on the V600, Epson Scan 2 6.7.84, 2026-11-25: ICAP_LIGHTPATH is
// accepted, CAP_EP_TPUENABLED stays FALSE and the scan comes from the
// reflective lamp). The ICA driver scans film in 16 bits per channel.
//
// Build: build.sh beside this file runs
//   xcrun clang -fobjc-arc -O2 -Wall -mmacosx-version-min=11.0 -arch arm64 -arch x86_64
//         -framework Foundation -framework ImageCaptureCore ica_bridge.m -o build/ica_bridge

#import <Foundation/Foundation.h>
#import <ImageCaptureCore/ImageCaptureCore.h>
#include <unistd.h>
#include <math.h>
#include <signal.h>
#include <time.h>
#include <sys/sysctl.h>
#include <sys/stat.h>
#include <dirent.h>
#include <fcntl.h>
#include <libproc.h>

#define BRIDGE_VERSION "6"                        // 2: the command trace (trace_path), 2026-11-26
                                                  // 3: the unit field and the driver error fields, 2026-12-21
                                                  // 4: removes the copy of the scan Image Capture leaves behind, 2026-12-21
                                                  // 5: does so too when the program that started it is gone, 2026-12-21
                                                  // 6: finds a scanner its driver renamed on first opening, 2026-12-29

static const double kMaxPixels = 115e6;          // the largest scan taken in one piece
static const double kDpiTolerance = 0.1;          // a resolution the driver changed by more is a change
static const double kLayoutTolerance = 0.002;     // ICA keeps areas as doubles; allow rounding
static const NSUInteger kMaxListedResolutions = 64; // more is a range written out, not a menu

static void emit(NSDictionary *event) {
    NSData *data = [NSJSONSerialization dataWithJSONObject:event options:0 error:nil];
    if (!data) return;
    fwrite(data.bytes, 1, data.length, stdout);
    fputc('\n', stdout);
    fflush(stdout);
}

#pragma mark The trace

static FILE *gTrace;
static int gTraceFD = -1;
static double gTraceStart, gTraceLast;
static unsigned long long gTraceBytes;
static BOOL gTraceFull;
// A trace is meant to be small enough to send with a report; past this the
// trace stops (one trace_truncated line) and only its end line is still written.
static const unsigned long long kTraceLimit = 4ull << 20;
static const double kHeartbeatSeconds = 10;       // a "waiting" line after this long without one

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);           // async-signal-safe, so onTerminate can use it
    return (double)ts.tv_sec + ts.tv_nsec / 1e9;
}

// A number with this many decimals, written as such (NSJSONSerialization writes a double's
// full binary value: 0.005 becomes 0.0050000000000000001).
static NSNumber *rounded(double value, int places) {
    if (!isfinite(value)) return @0;
    return [NSDecimalNumber decimalNumberWithString:[NSString stringWithFormat:@"%.*f", places, value]
                                             locale:@{NSLocaleDecimalSeparator: @"."}];
}

static NSNumber *traceSeconds(void) { return rounded(now() - gTraceStart, 3); }

static id orNull(id value) { return value ?: [NSNull null]; }

static void trace(NSString *event, NSDictionary *fields) {
    if (!gTrace) return;
    BOOL end = [event isEqual:@"end"];
    if (gTraceFull && !end) return;
    NSMutableDictionary *e = [NSMutableDictionary dictionaryWithDictionary:fields ?: @{}];
    e[@"t"] = traceSeconds();
    e[@"event"] = event;
    // dataWithJSONObject raises on what JSON cannot hold (NaN, odd objects), so check first.
    NSData *data = [NSJSONSerialization isValidJSONObject:e] ? [NSJSONSerialization dataWithJSONObject:e options:0 error:nil] : nil;
    if (!data) data = [NSJSONSerialization dataWithJSONObject:@{@"event": event, @"t": e[@"t"], @"unwritable": @YES} options:0 error:nil];
    if (!end && gTraceBytes + data.length + 1 > kTraceLimit) {
        gTraceFull = YES;
        data = [NSJSONSerialization dataWithJSONObject:@{@"event": @"trace_truncated", @"t": e[@"t"],
                                                         @"limit_bytes": @(kTraceLimit)} options:0 error:nil];
    }
    fwrite(data.bytes, 1, data.length, gTrace);
    fputc('\n', gTrace);
    fflush(gTrace);
    gTraceBytes += data.length + 1;
    gTraceLast = now();
}

static size_t appendText(char *out, size_t at, size_t cap, const char *text) {
    while (*text && at + 1 < cap) out[at++] = *text++;
    return at;
}

static size_t appendNumber(char *out, size_t at, size_t cap, long value) {
    char digits[24];
    int n = 0;
    if (value < 0) { at = appendText(out, at, cap, "-"); value = -value; }
    do { digits[n++] = (char)('0' + value % 10); value /= 10; } while (value && n < 23);
    while (n && at + 1 < cap) out[at++] = digits[--n];
    return at;
}

// A caller may stop the connector with SIGTERM at its deadline or after Cancel's grace time.
// Only async-signal-safe calls here: a fixed end line, then exit. The line starts
// with a newline in case the signal cut a line short.
static void onTerminate(int sig) {
    if (gTraceFD >= 0) {
        char line[160];
        long ms = (long)((now() - gTraceStart) * 1000);
        size_t n = appendText(line, 0, sizeof line, "\n{\"event\":\"end\",\"ok\":false,\"code\":\"terminated\",\"signal\":");
        n = appendNumber(line, n, sizeof line, sig);
        n = appendText(line, n, sizeof line, ",\"t\":");
        n = appendNumber(line, n, sizeof line, ms / 1000);
        n = appendText(line, n, sizeof line, ".");
        if (ms % 1000 < 100) n = appendText(line, n, sizeof line, ms % 1000 < 10 ? "00" : "0");
        n = appendNumber(line, n, sizeof line, ms % 1000);
        n = appendText(line, n, sizeof line, "}\n");
        ssize_t ignored = write(gTraceFD, line, n);
        (void)ignored;
    }
    _exit(128 + sig);
}

static NSDictionary *errorInfo(NSError *error) {
    if (!error) return @{};
    NSMutableDictionary *d = [@{@"domain": error.domain ?: @"", @"code": @(error.code),
                                @"text": error.localizedDescription ?: @""} mutableCopy];
    NSMutableArray *keys = [NSMutableArray array];
    for (id key in error.userInfo) [keys addObject:[key description]];
    d[@"user_info_keys"] = [keys sortedArrayUsingSelector:@selector(compare:)];
    NSError *under = error.userInfo[NSUnderlyingErrorKey];
    if ([under isKindOfClass:NSError.class])
        d[@"underlying"] = @{@"domain": under.domain ?: @"", @"code": @(under.code), @"text": under.localizedDescription ?: @""};
    return d;
}

// An index set as [first, last] ranges (a resolution set can hold thousands of values).
static NSArray *indexRanges(NSIndexSet *set) {
    NSMutableArray *out = [NSMutableArray array];
    [set enumerateRangesUsingBlock:^(NSRange range, BOOL *stop) {
        [out addObject:@[@(range.location), @(NSMaxRange(range) - 1)]];
        if (out.count >= 64) *stop = YES;
    }];
    return out;
}

static NSArray *indexList(NSIndexSet *set, NSUInteger cap) {
    NSMutableArray *out = [NSMutableArray array];
    [set enumerateIndexesUsingBlock:^(NSUInteger value, BOOL *stop) {
        [out addObject:@(value)];
        if (out.count >= cap) *stop = YES;
    }];
    return out;
}

static id jsonValue(id value) {
    if (!value) return [NSNull null];
    if ([value isKindOfClass:NSString.class]) return value;
    if ([value isKindOfClass:NSNumber.class]) return isfinite([value doubleValue]) ? value : [value description];
    if ([value isKindOfClass:NSArray.class]) {
        NSMutableArray *out = [NSMutableArray array];
        for (id item in value) { [out addObject:jsonValue(item)]; if (out.count >= 24) break; }
        return out;
    }
    return [value description] ?: @"";
}

static NSString *hex16(NSInteger value) { return [NSString stringWithFormat:@"0x%04lX", (long)value & 0xFFFF]; }

static NSString *unitName(ICScannerFunctionalUnitType type) {
    switch (type) {
        case ICScannerFunctionalUnitTypeFlatbed: return @"flatbed";
        case ICScannerFunctionalUnitTypePositiveTransparency: return @"positive transparency";
        case ICScannerFunctionalUnitTypeNegativeTransparency: return @"negative transparency";
        case ICScannerFunctionalUnitTypeDocumentFeeder: return @"document feeder";
    }
    return [NSString stringWithFormat:@"unit %ld", (long)type];
}

static NSArray *rectArray(NSRect r) {
    return @[rounded(NSMinX(r), 4), rounded(NSMinY(r), 4), rounded(NSMaxX(r), 4), rounded(NSMaxY(r), 4)];
}

static NSDictionary *featureInfo(ICScannerFeature *feature) {
    NSMutableDictionary *d = [@{@"name": feature.internalName ?: @"", @"label": feature.humanReadableName ?: @"",
                                @"type": @(feature.type)} mutableCopy];
    if ([feature isKindOfClass:ICScannerFeatureEnumeration.class]) {
        ICScannerFeatureEnumeration *f = (ICScannerFeatureEnumeration *)feature;
        d[@"value"] = jsonValue(f.currentValue);
        d[@"values"] = jsonValue(f.values);
    } else if ([feature isKindOfClass:ICScannerFeatureRange.class]) {
        ICScannerFeatureRange *f = (ICScannerFeatureRange *)feature;
        d[@"value"] = jsonValue(@(f.currentValue));
        d[@"range"] = @[jsonValue(@(f.minValue)), jsonValue(@(f.maxValue)), jsonValue(@(f.stepSize))];
    } else if ([feature isKindOfClass:ICScannerFeatureBoolean.class]) {
        d[@"value"] = @(((ICScannerFeatureBoolean *)feature).value);
    }
    return d;
}

// Everything the functional unit says about itself (getters only: nothing goes to the scanner).
static NSDictionary *unitInfo(ICScannerFunctionalUnit *unit) {
    NSMutableDictionary *d = [NSMutableDictionary dictionary];
    d[@"type"] = @(unit.type);
    d[@"type_name"] = unitName(unit.type);
    d[@"measurement_unit"] = @(unit.measurementUnit);
    d[@"physical_size"] = @[@(unit.physicalSize.width), @(unit.physicalSize.height)];
    d[@"native_resolution"] = @[@(unit.nativeXResolution), @(unit.nativeYResolution)];
    d[@"resolutions"] = indexRanges(unit.supportedResolutions);
    d[@"preferred_resolutions"] = indexList(unit.preferredResolutions, 40);
    d[@"bit_depths"] = indexList(unit.supportedBitDepths, 16);
    d[@"bit_depth"] = @(unit.bitDepth);
    d[@"pixel_data_type"] = @(unit.pixelDataType);
    d[@"scale_factor"] = @(unit.scaleFactor);
    d[@"orientation"] = @(unit.scanAreaOrientation);
    d[@"templates"] = @(unit.templates.count);
    d[@"measurement_units"] = indexList(unit.supportedMeasurementUnits, 8);
    d[@"resolution"] = @(unit.resolution);
    d[@"scan_area"] = rectArray(unit.scanArea);
    d[@"overview_scan"] = @(unit.canPerformOverviewScan);
    d[@"state"] = @(unit.state);
    if ([unit respondsToSelector:@selector(documentType)]) d[@"document_type"] = jsonValue([unit valueForKey:@"documentType"]);
    if ([unit respondsToSelector:@selector(supportedDocumentTypes)]) {
        id types = [unit valueForKey:@"supportedDocumentTypes"];
        d[@"supported_document_types"] = [types isKindOfClass:NSIndexSet.class] ? indexList(types, 64) : jsonValue(types);
    }
    if ([unit respondsToSelector:@selector(documentSize)]) {
        ICSize size = ((ICScannerFunctionalUnitPositiveTransparency *)unit).documentSize;   // the same getter on every unit that has one
        d[@"document_size"] = @[@(size.width), @(size.height)];
    }
    NSMutableArray *features = [NSMutableArray array];
    for (ICScannerFeature *feature in unit.vendorFeatures) [features addObject:featureInfo(feature)];
    d[@"vendor_features"] = features;
    return d;
}

// The request as the trace keeps it: no paths (they name the user's folders).
static NSDictionary *traceableRequest(NSDictionary *request) {
    NSMutableDictionary *r = [NSMutableDictionary dictionary];
    for (NSString *key in @[@"command", @"device_id", @"dpi", @"bit_depth", @"film_type", @"ice", @"region_inches",
                            @"strict_resolution", @"timeout", @"unit"])
        if (request[key]) r[key] = jsonValue(request[key]);
    return r;
}

static NSNumber *translated(void) {
    int value = 0;
    size_t size = sizeof value;
    if (sysctlbyname("sysctl.proc_translated", &value, &size, NULL, 0) != 0) return @NO;  // Intel Macs have no such key
    return value == 1 ? @YES : @NO;
}

static void openTrace(NSDictionary *request) {
    NSString *path = [request[@"trace_path"] isKindOfClass:NSString.class] ? request[@"trace_path"] : nil;
    if (!path.length) return;
    gTrace = fopen(path.fileSystemRepresentation, "a");
    if (!gTrace) return;
    gTraceFD = fileno(gTrace);
    gTraceStart = gTraceLast = now();
    signal(SIGTERM, onTerminate);
    NSOperatingSystemVersion os = [NSProcessInfo processInfo].operatingSystemVersion;
    NSString *framework = [NSBundle bundleWithIdentifier:@"com.apple.ImageCaptureCore"].infoDictionary[@"CFBundleShortVersionString"];
#if defined(__arm64__)
    NSString *arch = @"arm64";
#else
    NSString *arch = @"x86_64";
#endif
    trace(@"start", @{@"bridge": @"ica", @"bridge_version": @BRIDGE_VERSION, @"request": traceableRequest(request),
                      @"macos": [NSString stringWithFormat:@"%ld.%ld.%ld", (long)os.majorVersion, (long)os.minorVersion, (long)os.patchVersion],
                      @"arch": arch, @"translated": translated(), @"image_capture_core": framework ?: @""});
}

static void closeTrace(NSDictionary *end) {
    if (!gTrace) return;
    trace(@"end", end);
    signal(SIGTERM, SIG_DFL);
    gTraceFD = -1;
    fclose(gTrace);
    gTrace = NULL;
}

static NSString *moduleVersion(ICDevice *device) {
    // The driver package version (for example 5.8.23), from the ICA module bundle.
    NSString *path = device.modulePath;
    if (path.length) {
        NSBundle *bundle = [NSBundle bundleWithPath:path];
        NSString *version = bundle.infoDictionary[@"CFBundleShortVersionString"];
        if (version.length) return version;
    }
    return device.moduleVersion ?: @"";
}

// A scanner is first listed by its USB name (GT-X970), and the maker's driver can rename it when it first opens it
// (EPSON GT-X970), so a caller can ask by a name no longer listed. Two names fit when, case and end spaces aside, they
// are the same, or one is the other with words in front and the shorter one has 3 characters and a digit (a name
// without a digit names no model).
static BOOL namesFit(NSString *a, NSString *b) {
    NSCharacterSet *spaces = NSCharacterSet.whitespaceCharacterSet;
    a = [a stringByTrimmingCharactersInSet:spaces].lowercaseString;
    b = [b stringByTrimmingCharactersInSet:spaces].lowercaseString;
    if ([a isEqual:b]) return YES;
    NSString *shorter = a.length < b.length ? a : b, *longer = a.length < b.length ? b : a;
    return shorter.length >= 3 && [shorter rangeOfCharacterFromSet:NSCharacterSet.decimalDigitCharacterSet].location != NSNotFound
        && [longer hasSuffix:[@" " stringByAppendingString:shorter]];
}

// The index of the ONE listed name that fits the wanted one, or -1 when none or several do: never a guess.
static NSInteger renamedIndex(id wanted, NSArray *names) {
    if (![wanted isKindOfClass:NSString.class]) return -1;
    NSInteger found = -1;
    for (NSUInteger i = 0; i < names.count; i++) {
        if (![names[i] isKindOfClass:NSString.class] || !namesFit(wanted, names[i])) continue;
        if (found >= 0) return -1;
        found = (NSInteger)i;
    }
    return found;
}

// A device as a caller sees it. Its id is its name, unless another attached scanner has the
// same name (two of one model): then its persistent id, so the two can be told apart. The
// name stays the name, and devicesEnumerated finds a device by either.
static NSDictionary *deviceInfo(ICScannerDevice *device, NSArray<ICScannerDevice *> *all) {
    NSString *name = device.name ?: @"Scanner";
    NSUInteger same = 0;
    for (ICScannerDevice *other in all) if ([(other.name ?: @"Scanner") isEqual:name]) same += 1;
    NSString *identifier = name;
    if (same > 1) identifier = device.persistentIDString.length ? device.persistentIDString
                             : device.UUIDString.length ? device.UUIDString : name;
    BOOL epson = device.usbVendorID == 0x04B8 || [name.uppercaseString containsString:@"EPSON"];
    return @{@"id": identifier, @"name": name, @"manufacturer": epson ? @"EPSON" : @"",
             @"driver_version": moduleVersion(device), @"driver_info": moduleVersion(device),
             @"driver_family": @"ica", @"module_path": device.modulePath ?: @"",
             @"usb_vendor_id": @(device.usbVendorID), @"usb_product_id": @(device.usbProductID),
             @"transport": device.transportType ?: @""};
}

// A device as the trace keeps it: what the system says it is (never its serial number).
static NSDictionary *deviceRow(ICDevice *device) {
    return @{@"name": device.name ?: @"", @"usb_vendor_id": hex16(device.usbVendorID),
             @"usb_product_id": hex16(device.usbProductID), @"usb_location": [NSString stringWithFormat:@"0x%08X", (unsigned)device.usbLocationID],
             @"transport": device.transportType ?: @"", @"product_kind": device.productKind ?: @"",
             @"module_path": device.modulePath ?: @"", @"module_version": moduleVersion(device),
             @"capabilities": device.capabilities ?: @[], @"remote": @(device.isRemote),
             @"has_open_session": @(device.hasOpenSession)};
}

#pragma mark The copy Image Capture leaves

// For a memory transfer, ImageCaptureCore still has the driver write the whole picture to a file. Inside this process
// it makes up a name (a UUID and ".ica") and picks the folder (NSTemporaryDirectory()); the driver writes the picture
// there, after a header of 112 bytes (ICARawFileHeader in Apple's ICADevices.h); the framework reads the bands back
// from it when the driver does not send them itself, and then leaves it (macOS 27.2.1, Epson's driver 5.8.23). No
// public property or callback names the file. So this class finds it and deletes it, once the scan has ended.
//
// It deletes at most one file, and only one it can prove is this scan's copy. Always: a plain file of this user, with
// one link, directly in that folder, named as above, that was not there before the scan was asked for. And one of:
//   1. This process had it open for reading while a band arrived: the framework was reading this scan's bands from it.
//   2. When no band came that way (a cancel or an error before the first one): it is the only such file that appeared
//      since the scan was asked for, this scanner's own driver was seen holding it open and has closed it
//      since, and it is empty or its header and size fit the scan that was asked for.
// Another program scanning at the same time makes a second file: 1 still tells them apart, and 2 then deletes nothing.
static const off_t kCopyHeaderBytes = 112;
static const double kCopyCloseSeconds = 3;        // how long to wait for the driver to let go of the file

typedef struct {                                  // the start of ICARawFileHeader
    uint32_t dataOffset, version, width, height, bytesPerRow, components, bitsPerComponent, bitsPerPixel,
             colorSpaceModel, bitmapInfo, orientation, dpi;
} CopyHeader;

typedef struct { double width, height, slack, dpi; int bits; } CopyExpected;   // slack: pixels, each way

@interface CopyWatch : NSObject
- (instancetype)initWithFolder:(NSString *)folder driver:(NSString *)modulePath;
- (void)look;                                     // often, from the scan request to the end
- (void)lookAtOwnFiles;                           // while a band is being delivered
- (NSDictionary *)removeExpecting:(CopyExpected)expected;   // once, at the end
@end

@implementation CopyWatch {
    int _folder;
    NSString *_path, *_driver;
    struct timespec _asked, _changed;
    NSMutableSet<NSString *> *_before;
    NSMutableDictionary<NSString *, NSNumber *> *_appeared;   // name: inode
    NSMutableSet<NSString *> *_byDriver;
    NSString *_own;
    ino_t _ownInode;
}

static BOOL isCopyName(NSString *name) {
    return name.length == 40 && [name hasSuffix:@".ica"] && [[NSUUID alloc] initWithUUIDString:[name substringToIndex:36]];
}

- (NSArray<NSString *> *)names {
    NSMutableArray *names = [NSMutableArray array];
    int fd = openat(_folder, ".", O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    DIR *dir = fd >= 0 ? fdopendir(fd) : NULL;
    if (!dir) { if (fd >= 0) close(fd); return names; }
    for (struct dirent *entry; (entry = readdir(dir));) {
        if (entry->d_namlen != 40) continue;
        NSString *name = @(entry->d_name);
        if (name && isCopyName(name)) [names addObject:name];
    }
    closedir(dir);
    return names;
}

- (instancetype)initWithFolder:(NSString *)folder driver:(NSString *)modulePath {
    self = [super init];
    _folder = open(folder.fileSystemRepresentation, O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    if (_folder < 0) return nil;
    _path = folder;
    char real[PATH_MAX];                          // as proc_pidpath will name it
    if (modulePath.length && realpath(modulePath.fileSystemRepresentation, real)) _driver = [@(real) stringByAppendingString:@"/"];
    _appeared = [NSMutableDictionary dictionary];
    _byDriver = [NSMutableSet set];
    _before = [NSMutableSet setWithArray:[self names]];
    clock_gettime(CLOCK_REALTIME, &_asked);
    return self;
}

- (void)dealloc { if (_folder >= 0) close(_folder); }

// The entry itself, never what a link points to.
- (BOOL)entry:(NSString *)name stat:(struct stat *)s {
    return fstatat(_folder, name.fileSystemRepresentation, s, AT_SYMLINK_NOFOLLOW) == 0;
}

- (BOOL)isPlain:(const struct stat *)s {
    return S_ISREG(s->st_mode) && s->st_uid == getuid() && s->st_nlink == 1
        && (s->st_birthtimespec.tv_sec > _asked.tv_sec
            || (s->st_birthtimespec.tv_sec == _asked.tv_sec && s->st_birthtimespec.tv_nsec >= _asked.tv_nsec));
}

// Whether this scanner's driver has the file open now. Only the driver's own processes are asked. A search through
// every process (proc_listpidspath) took 40 times as long, looks at what others have open on network drives as well,
// and in one scan this program stood still for 33 seconds with it.
- (BOOL)driverHolds:(NSString *)name {
    pid_t pids[8192];
    int count = _driver ? proc_listallpids(pids, sizeof pids) : 0;
    for (int i = 0; i < count; i++) {
        char program[PROC_PIDPATHINFO_MAXSIZE];
        if (proc_pidpath(pids[i], program, sizeof program) <= 0 || strncmp(program, _driver.fileSystemRepresentation, strlen(_driver.fileSystemRepresentation)) != 0) continue;
        struct proc_fdinfo files[1024];
        int bytes = proc_pidinfo(pids[i], PROC_PIDLISTFDS, 0, files, sizeof files);
        for (int k = 0; k < bytes / (int)sizeof files[0]; k++) {
            struct vnode_fdinfowithpath info;
            if (files[k].proc_fdtype != PROX_FDTYPE_VNODE
                || proc_pidfdinfo(pids[i], files[k].proc_fd, PROC_PIDFDVNODEPATHINFO, &info, sizeof info) != sizeof info) continue;
            struct stat s;
            if ([@(info.pvip.vip_path).lastPathComponent isEqual:name] && [self entry:name stat:&s]
                && s.st_ino == info.pvip.vip_vi.vi_stat.vst_ino && (uint32_t)s.st_dev == info.pvip.vip_vi.vi_stat.vst_dev) return YES;
        }
    }
    return NO;
}

- (void)look {
    struct stat folder;
    if (fstat(_folder, &folder) != 0) return;
    if (folder.st_mtimespec.tv_sec != _changed.tv_sec || folder.st_mtimespec.tv_nsec != _changed.tv_nsec) {
        _changed = folder.st_mtimespec;
        for (NSString *name in [self names]) {
            struct stat s;
            if ([_before containsObject:name] || _appeared[name] || ![self entry:name stat:&s]) continue;
            _appeared[name] = @(s.st_ino);
        }
    }
    for (NSString *name in _appeared) {
        if (![_byDriver containsObject:name] && [self driverHolds:name]) [_byDriver addObject:name];
    }
}

- (void)lookAtOwnFiles {
    if (_own) return;
    int found = 0, limit = MIN(getdtablesize(), 4096);
    NSString *own = nil;
    ino_t inode = 0;
    for (int fd = 0; fd < limit; fd++) {
        char path[MAXPATHLEN];
        struct stat mine, entry;
        int flags = fcntl(fd, F_GETFL);
        if (flags < 0 || (flags & O_ACCMODE) != O_RDONLY || fcntl(fd, F_GETPATH, path) != 0) continue;
        NSString *name = @(path).lastPathComponent;
        if (!name || !isCopyName(name) || [_before containsObject:name]) continue;
        // The same file as the entry of that name in the folder, so not one of that name elsewhere.
        if (fstat(fd, &mine) != 0 || ![self entry:name stat:&entry] || mine.st_ino != entry.st_ino || mine.st_dev != entry.st_dev) continue;
        found += 1;
        own = name;
        inode = entry.st_ino;
    }
    if (found == 1) { _own = own; _ownInode = inode; }
}

// Empty, or a header that describes the scan asked for and no more bytes than it announces.
// Reads the header only.
- (BOOL)file:(NSString *)name size:(off_t)size fits:(CopyExpected)expected {
    if (size == 0) return YES;
    if (size < kCopyHeaderBytes) return NO;
    CopyHeader h;
    int fd = openat(_folder, name.fileSystemRepresentation, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) return NO;
    ssize_t got = pread(fd, &h, sizeof h, 0);
    close(fd);
    return got == sizeof h && h.dataOffset == kCopyHeaderBytes && h.components == 3 && (int)h.bitsPerComponent == expected.bits
        && fabs(h.dpi - expected.dpi) < 1 && fabs(h.width - expected.width) <= expected.slack
        && fabs(h.height - expected.height) <= expected.slack && h.bytesPerRow >= h.width * 3ull * expected.bits / 8
        && size <= kCopyHeaderBytes + (off_t)h.bytesPerRow * h.height;
}

- (NSDictionary *)removeExpecting:(CopyExpected)expected {
    [self look];
    NSString *name = _own;
    ino_t inode = _ownInode;
    struct stat s;
    if (!name && _appeared.count == 1 && [_byDriver containsObject:_appeared.allKeys[0]]) {
        NSString *only = _appeared.allKeys[0];
        double until = now() + kCopyCloseSeconds;
        BOOL held;
        while ((held = [self driverHolds:only]) && now() < until) usleep(100000);
        if (!held && [self entry:only stat:&s] && [self file:only size:s.st_size fits:expected]) {
            name = only;
            inode = _appeared[only].unsignedLongLongValue;
        }
    }
    BOOL removed = name && [self entry:name stat:&s] && s.st_ino == inode && [self isPlain:&s]
        && unlinkat(_folder, name.fileSystemRepresentation, 0) == 0;
    NSUInteger left = 0;
    for (NSString *other in _own ? @[_own] : _appeared.allKeys) {
        struct stat still;
        if ([self entry:other stat:&still]) left += 1;
    }
    return @{@"removed": @(removed ? 1 : 0), @"removed_bytes": @(removed ? s.st_size : 0), @"left": @(left)};
}

@end

// The names of the driver features this bridge switches off (read from the V600's driver).
static NSArray<NSString *> *offFeatureNames(void) {
    return @[@"VF_UNSHARPMASK", @"VF_DESCREEN", @"VF_BACKLIGHTCORRECTION", @"VF_DUSTREMOVAL", @"VF_COLORRESTORATION"];
}

static ICScannerFeature *vendorFeature(ICScannerFunctionalUnit *unit, NSString *name);

@interface Bridge : NSObject <ICDeviceBrowserDelegate, ICScannerDeviceDelegate>
@property (strong) NSDictionary *request;
@property (strong) ICDeviceBrowser *browser;
@property (strong) NSMutableArray<ICScannerDevice *> *scanners;
@property (strong) ICScannerDevice *scanner;
@property (strong) ICScannerFunctionalUnit *unit;
@property (assign) ICScannerFunctionalUnitType wantedUnit;
@property (assign) BOOL flatbed;                  // "unit": "flatbed" in the request
@property (strong) NSError *driverError;          // the first error the driver raised during the scan
@property (assign) int selectAttempt, session;
@property (assign) BOOL reopening, everOpened;
@property (assign) BOOL enumerated, sessionOpen, scanning, cancelRequested, finished;
@property (strong) NSDictionary *pendingResult;
@property (strong) NSDictionary *pendingError;
// Scan state
@property (assign) FILE *output;
@property (strong) NSString *outputPath;
@property (assign) NSUInteger width, height, rowsWritten, bytesPerPixel, bands, largestBand;
@property (assign) int bitDepth;
@property (strong) NSArray *region;
@property (assign) double dpi;
@property (strong) NSDate *started, *firstBand, *lastProgress;
@property (assign) pid_t parent;
// For the trace
@property (assign) double begun, sessionAsked, scanAsked, lastBandTraced;
@property (assign) NSUInteger tracedBands, bandEnd, bandIrregularities;
@property (strong) NSString *colorProfile;
@property (assign) NSUInteger bandBits;
@property (assign) BOOL bandBigEndian;
@property (strong) NSArray *featuresOff, *featuresMissing;
@property (strong) CopyWatch *copies;             // from the scan request on
@end

// What arrived, as a coarse histogram of the high byte of every 16th sample on every
// 8th row: enough to tell "no light came through" from a normal scan, and no picture.
static uint64_t gLevels[3][256];
static uint64_t gLevelSamples;

@implementation Bridge

- (void)start {
    self.parent = getppid();
    self.begun = now();
    self.scanners = [NSMutableArray array];
    self.browser = [ICDeviceBrowser new];
    self.browser.delegate = self;
    self.browser.browsedDeviceTypeMask = ICDeviceTypeMaskScanner | ICDeviceLocationTypeMaskLocal;
    [self progress:0.01 message:@"Looking for scanners" detail:nil];
    [self.browser start];
    // Watch for Cancel and for the caller going away, ten times a second.
    [NSTimer scheduledTimerWithTimeInterval:0.1 repeats:YES block:^(NSTimer *timer) { [self tick]; }];
    // Discovery normally answers in well under a second; USB enumeration can lag.
    [self after:12 run:^{
        if (!self.enumerated) {
            trace(@"browse_timeout", @{@"seconds": @12, @"scanners": @(self.scanners.count)});
            self.enumerated = YES;
            [self devicesEnumerated];
        }
    }];
}

- (NSNumber *)elapsed { return rounded(now() - self.begun, 2); }

- (void)after:(double)seconds run:(dispatch_block_t)block {
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(seconds * NSEC_PER_SEC)), dispatch_get_main_queue(), block);
}

- (void)tick {
    [self.copies look];
    if (self.finished) return;
    if (gTrace && now() - gTraceLast >= kHeartbeatSeconds)
        // Nothing has happened for a while: says where the driver went quiet.
        trace(@"waiting", @{@"session_open": @(self.sessionOpen), @"unit": self.unit ? (id)unitName(self.unit.type) : [NSNull null],
                            @"scanning": @(self.scanning), @"rows": @(self.rowsWritten), @"height": @(self.height),
                            @"bands": @(self.bands), @"unit_state": self.unit ? (id)@(self.unit.state) : [NSNull null]});
    BOOL orphaned = getppid() != self.parent;
    NSString *cancelFile = self.request[@"cancel_file"];
    BOOL cancelled = cancelFile.length && [[NSFileManager defaultManager] fileExistsAtPath:cancelFile];
    if ((cancelled || orphaned) && !self.cancelRequested) {
        trace(@"cancel", @{@"reason": cancelled ? @"cancel pressed" : @"the app went away", @"scanning": @(self.scanning)});
        self.cancelRequested = YES;
        if (self.scanning) {
            // The driver stops the carriage itself; the result arrives through
            // didCompleteScanWithError.
            [self.scanner cancelScan];
        } else {
            [self failWith:@"Scan cancelled." code:@"cancelled"];
        }
    }
}

- (void)progress:(double)fraction message:(NSString *)message detail:(NSString *)detail {
    NSMutableDictionary *event = [@{@"event": @"progress", @"fraction": @(fraction), @"message": message} mutableCopy];
    if (detail.length) event[@"detail"] = detail;
    emit(event);
}

#pragma mark Finishing

- (void)finishWithResult:(NSDictionary *)result {
    if (self.finished) return;
    self.pendingResult = result;
    [self closeAndExit];
}

- (void)failWith:(NSString *)message code:(NSString *)code {
    if (self.finished) return;
    NSMutableDictionary *error = [@{@"event": @"error", @"message": message} mutableCopy];
    if (code) error[@"code"] = code;
    if (self.driverError) {
        // What the driver itself said, which the message may not show (a scan can end with no rows
        // and no error of its own after the driver raised one).
        error[@"driver_error_code"] = @(self.driverError.code);
        error[@"driver_error_domain"] = self.driverError.domain ?: @"";
        error[@"driver_error_text"] = self.driverError.localizedDescription ?: @"";
    }
    self.pendingError = error;
    trace(@"fail", @{@"message": message ?: @"", @"code": code ?: @"", @"scanning": @(self.scanning),
                     @"rows": @(self.rowsWritten), @"height": @(self.height)});
    [self closeAndExit];
}

- (void)closeAndExit {
    self.finished = YES;
    if (self.output) { fclose(self.output); self.output = NULL; }
    if (self.scanner && self.sessionOpen) {
        // An ICA session left open holds the scanner from every other program
        // (a crashed probe's session stalled Epson Scan 2 for 149 s), so it is
        // always closed, and the answer is sent once it is.
        trace(@"close_session", nil);
        [self.scanner requestCloseSession];
        [self after:8 run:^{
            trace(@"close_session_timeout", @{@"seconds": @8});
            [self exitNow];
        }];
    } else {
        [self exitNow];
    }
}

- (void)exitNow {
    static BOOL done = NO;
    if (done) return;
    done = YES;
    if (self.copies) {
        // After the session closed, so the driver is done with the file. The size is the one that arrived,
        // or, before any row did, the one asked for (drivers round it a little).
        double width = ([self.region[2] doubleValue] - [self.region[0] doubleValue]) * self.dpi;
        double height = ([self.region[3] doubleValue] - [self.region[1] doubleValue]) * self.dpi;
        CopyExpected expected = {self.width ?: width, self.height ?: height, self.width ? 0 : 8 + 0.02 * MAX(width, height),
                                 self.dpi, self.bitDepth};
        NSDictionary *copy = [self.copies removeExpecting:expected];
        trace(@"scan_copy", copy);
        NSMutableDictionary *answer = [(self.pendingError ?: self.pendingResult) mutableCopy];
        answer[@"scan_copy"] = copy;
        if (self.pendingError) self.pendingError = answer; else self.pendingResult = answer;
    }
    NSMutableDictionary *end = [@{@"ok": self.pendingError ? @NO : @YES, @"seconds": [self elapsed]} mutableCopy];
    if (self.pendingError) {
        end[@"code"] = self.pendingError[@"code"] ?: @"";
        end[@"message"] = self.pendingError[@"message"] ?: @"";
    }
    closeTrace(end);
    if (self.pendingError) emit(self.pendingError);
    else if (self.pendingResult) emit(@{@"event": @"result", @"data": self.pendingResult});
    [self.browser stop];
    exit(0);
}

#pragma mark Discovery

- (void)deviceBrowser:(ICDeviceBrowser *)browser didAddDevice:(ICDevice *)device moreComing:(BOOL)moreComing {
    trace(@"device_added", @{@"device": deviceRow(device), @"scanner": @([device isKindOfClass:ICScannerDevice.class]),
                             @"seconds": [self elapsed]});
    if ([device isKindOfClass:ICScannerDevice.class]) [self.scanners addObject:(ICScannerDevice *)device];
    if (self.enumerated && !self.scanner) [self devicesEnumerated];
}

- (void)deviceBrowser:(ICDeviceBrowser *)browser didRemoveDevice:(ICDevice *)device moreGoing:(BOOL)moreGoing {
    trace(@"device_removed", @{@"name": device.name ?: @"", @"usb_product_id": hex16(device.usbProductID)});
    [self.scanners removeObject:(ICScannerDevice *)device];
}

- (void)deviceBrowserDidEnumerateLocalDevices:(ICDeviceBrowser *)browser {
    trace(@"enumerated", @{@"scanners": @(self.scanners.count), @"seconds": [self elapsed]});
    if (self.enumerated) return;
    // A device can be announced just after the enumeration note.
    [self after:0.3 run:^{
        if (!self.enumerated) { self.enumerated = YES; [self devicesEnumerated]; }
    }];
}

- (void)devicesEnumerated {
    if (self.finished || self.scanner) return;
    NSString *command = self.request[@"command"];
    NSMutableArray *seen = [NSMutableArray array];
    for (ICScannerDevice *device in self.scanners) [seen addObject:deviceRow(device)];
    trace(@"devices", @{@"scanners": seen, @"seconds": [self elapsed]});
    if ([command isEqual:@"list"]) {
        NSMutableArray *rows = [NSMutableArray array];
        for (ICScannerDevice *device in self.scanners) [rows addObject:deviceInfo(device, self.scanners)];
        [self finishWithResult:(id)rows];
        return;
    }
    NSString *wanted = self.request[@"device_id"];
    for (ICScannerDevice *device in self.scanners) {
        if ([device.name isEqual:wanted] || [device.UUIDString isEqual:wanted] || [device.persistentIDString isEqual:wanted]) {
            self.scanner = device;
            break;
        }
    }
    // Only against the whole list: a scanner still to come could be a second one that fits.
    if (!self.scanner && self.enumerated) {
        NSMutableArray *names = [NSMutableArray array];
        for (ICScannerDevice *device in self.scanners) [names addObject:orNull(device.name)];
        NSInteger index = renamedIndex(wanted, names);
        if (index >= 0) {
            self.scanner = self.scanners[(NSUInteger)index];
            trace(@"renamed", @{@"wanted": jsonValue(wanted), @"name": orNull(self.scanner.name)});
        }
    }
    if (!self.scanner) {
        trace(@"not_found", @{@"wanted": jsonValue(wanted), @"enumerated": @(self.enumerated)});
        // The ICA device disappears when the scanner is switched off or unplugged.
        if (self.enumerated) {
            [self failWith:@"The scanner is not answering. If it was just switched on, give it a few seconds; "
                           @"otherwise check that it is switched on and its USB cable is connected. Then press Refresh."
                      code:@"not_answering"];
        }
        return;
    }
    self.scanner.delegate = self;
    [self progress:0.02 message:@"Opening the scanner" detail:nil];
    trace(@"open_session", @{@"device": deviceRow(self.scanner)});
    self.sessionAsked = now();
    [self.scanner requestOpenSession];
    [self after:60 run:^{
        if (!self.everOpened && !self.finished)
            [self failWith:@"The scanner did not open within a minute. Close Image Capture, Preview, Epson Scan 2 "
                           @"and other scanning programs, check the scanner is switched on, then press Refresh."
                      code:@"not_answering"];
    }];
}

#pragma mark Session

- (void)device:(ICDevice *)device didOpenSessionWithError:(NSError *)error {
    trace(@"session_opened", @{@"session": @(self.session), @"error": errorInfo(error),
                               @"seconds": rounded(now() - self.sessionAsked, 2)});
    if (error) {
        [self failWith:[NSString stringWithFormat:@"The scanner could not be opened: another program may be using it. "
                        @"Close Image Capture, Preview, Epson Scan 2 and other scanning programs, then press Refresh. (%@)",
                        error.localizedDescription] code:@"busy"];
        return;
    }
    self.sessionOpen = YES;
    self.everOpened = YES;
}

- (void)deviceDidBecomeReady:(ICDevice *)device {
    trace(@"ready", @{@"units": self.scanner.availableFunctionalUnitTypes ?: @[],
                      @"seconds": rounded(now() - self.sessionAsked, 2)});
    [self chooseFilmUnit:0];
}

// Right after a scan the driver can open a session listing only its flatbed
// (seen on the V600, ICA driver 5.8.23, 2026-11-25: [0] instead of [0, 1, 2]).
// Such a session never offers the film unit, however long it is asked, but
// the next session does. So the film unit is asked for every half second for
// three seconds, and then the session is closed and opened again, up to four
// sessions in all.
static const int kSelectAttempts = 6;
static const int kSessions = 4;

- (void)chooseFilmUnit:(int)attempt {
    if (self.finished || self.unit || self.reopening) return;
    if (self.flatbed) { [self chooseUnit:ICScannerFunctionalUnitTypeFlatbed attempt:attempt]; return; }
    NSArray<NSNumber *> *units = self.scanner.availableFunctionalUnitTypes;
    BOOL positive = [units containsObject:@(ICScannerFunctionalUnitTypePositiveTransparency)];
    BOOL negative = [units containsObject:@(ICScannerFunctionalUnitTypeNegativeTransparency)];
    if (attempt >= kSelectAttempts) {
        if (self.session + 1 < kSessions) {
            trace(@"reopen_session", @{@"session": @(self.session + 1), @"units": units ?: @[]});
            self.reopening = YES;
            self.session += 1;
            [self progress:0.03 message:@"Waiting for the scanner's film unit" detail:nil];
            [self.scanner requestCloseSession];
            return;
        }
        trace(@"no_film_unit", @{@"units": units ?: @[], @"sessions": @(self.session + 1)});
        if ([self.request[@"command"] isEqual:@"capabilities"]) {
            NSMutableDictionary *raw = [self baseCapabilities];
            raw[@"film_supported"] = @NO;
            [self finishWithResult:raw];
        } else {
            [self failWith:[NSString stringWithFormat:@"The scanner's driver offers no film unit (units %@). Choose a "
                            @"scanner with a transparency unit, or switch the scanner off and on and press Refresh.",
                            [units componentsJoinedByString:@", "]] code:nil];
        }
        return;
    }
    // The positive unit returns the film as the light passes through it, which
    // is what a film program develops itself (negatives stay orange negatives).
    self.wantedUnit = (negative && !positive) ? ICScannerFunctionalUnitTypeNegativeTransparency
                                              : ICScannerFunctionalUnitTypePositiveTransparency;
    self.selectAttempt = attempt;
    if (attempt == 0 || attempt == kSelectAttempts - 1)       // the first and last ask of each session
        trace(@"select_unit", @{@"attempt": @(attempt), @"session": @(self.session), @"units": units ?: @[],
                                @"wanted": unitName(self.wantedUnit)});
    [self.scanner requestSelectFunctionalUnit:self.wantedUnit];
    [self after:0.5 run:^{
        if (!self.unit && self.selectAttempt == attempt && !self.reopening) [self chooseFilmUnit:attempt + 1];
    }];
}

// The flatbed, asked for the same way as the film unit: every half second, then in a new session.
- (void)chooseUnit:(ICScannerFunctionalUnitType)type attempt:(int)attempt {
    NSArray<NSNumber *> *units = self.scanner.availableFunctionalUnitTypes;
    if (attempt >= kSelectAttempts) {
        if (self.session + 1 < kSessions) {
            trace(@"reopen_session", @{@"session": @(self.session + 1), @"units": units ?: @[]});
            self.reopening = YES;
            self.session += 1;
            [self progress:0.03 message:@"Waiting for the scanner's flatbed" detail:nil];
            [self.scanner requestCloseSession];
            return;
        }
        trace(@"no_flatbed", @{@"units": units ?: @[], @"sessions": @(self.session + 1)});
        [self failWith:[NSString stringWithFormat:@"The scanner's driver offers no flatbed (units %@). "
                        @"Switch the scanner off and on and try again.", [units componentsJoinedByString:@", "]] code:nil];
        return;
    }
    self.wantedUnit = type;
    self.selectAttempt = attempt;
    if (attempt == 0 || attempt == kSelectAttempts - 1)
        trace(@"select_unit", @{@"attempt": @(attempt), @"session": @(self.session), @"units": units ?: @[],
                                @"wanted": unitName(type)});
    [self.scanner requestSelectFunctionalUnit:type];
    [self after:0.5 run:^{
        if (!self.unit && self.selectAttempt == attempt && !self.reopening) [self chooseFilmUnit:attempt + 1];
    }];
}

- (NSString *)scanningText { return self.flatbed ? @"Scanning" : @"Scanning film"; }

- (void)device:(ICDevice *)device didCloseSessionWithError:(NSError *)error {
    trace(@"session_closed", @{@"error": errorInfo(error), @"reopening": @(self.reopening), @"finished": @(self.finished)});
    self.sessionOpen = NO;
    if (self.finished) { [self exitNow]; return; }
    if (self.reopening) {
        [self after:1.0 run:^{
            if (self.finished) return;
            self.reopening = NO;
            self.selectAttempt = -1;
            [self.scanner requestOpenSession];
        }];
    }
}

- (void)didRemoveDevice:(ICDevice *)device {
    trace(@"device_gone", @{@"scanning": @(self.scanning), @"rows": @(self.rowsWritten)});
    if (!self.finished)
        [self failWith:@"The scanner was disconnected. Check that it is switched on and its USB cable is connected, then press Refresh."
                  code:@"not_answering"];
}

- (void)device:(ICDevice *)device didEncounterError:(NSError *)error {
    trace(@"device_error", @{@"error": errorInfo(error), @"scanning": @(self.scanning), @"unit": @(self.unit != nil)});
    // While scanning, the driver may report it again through didCompleteScanWithError, or end the scan
    // with no error and no rows (the V600 with the document mat left in its lid, error -9933). Either way the
    // first one is kept for the error event.
    if (self.scanning && !self.driverError) self.driverError = error;
    if (!self.scanning && !self.finished && self.unit) {
        if (!self.driverError) self.driverError = error;
        [self failWith:[NSString stringWithFormat:@"The scanner reported an error: %@", error.localizedDescription] code:nil];
    }
}

- (void)device:(ICDevice *)device didReceiveStatusInformation:(NSDictionary<ICDeviceStatus, id> *)status {
    NSString *text = status[ICLocalizedStatusNotificationKey];
    NSString *key = status[ICStatusNotificationKey];
    trace(@"status", @{@"key": jsonValue(key), @"text": jsonValue(text), @"scanning": @(self.scanning)});
    if ([key isEqual:ICScannerStatusWarmingUp]) text = text.length ? text : @"Warming up the lamp";
    if (text.length && !self.finished) [self progress:self.scanning ? 0.06 : 0.03 message:[self scanningText] detail:text];
}

#pragma mark Capabilities

- (NSMutableDictionary *)baseCapabilities {
    NSMutableDictionary *raw = [NSMutableDictionary dictionary];
    raw[@"source"] = deviceInfo(self.scanner, self.scanners);
    raw[@"units"] = self.scanner.availableFunctionalUnitTypes ?: @[];
    raw[@"ice_supported"] = @NO;
    raw[@"ice_confirmed"] = @NO;
    raw[@"ice_reason"] = @"Epson's Mac drivers do not include Digital ICE, so scans on a Mac are made without it.";
    return raw;
}

- (void)scannerDevice:(ICScannerDevice *)scanner didSelectFunctionalUnit:(ICScannerFunctionalUnit *)unit error:(NSError *)error {
    // ImageCaptureCore first answers with an empty unit, then with the one asked for.
    if (!self.finished && !self.unit && (error || (unit && unit.type == self.wantedUnit)))
        trace(@"unit_selected", @{@"type": unit ? (id)unitName(unit.type) : [NSNull null], @"error": errorInfo(error),
                                  @"attempt": @(self.selectAttempt), @"session": @(self.session)});
    if (self.finished || self.unit || !unit || unit.type != self.wantedUnit) return;
    if (error) {
        [self failWith:[NSString stringWithFormat:@"The %@ could not be selected: %@", self.flatbed ? @"flatbed" : @"film unit",
                        error.localizedDescription] code:nil];
        return;
    }
    self.unit = unit;
    unit.measurementUnit = ICScannerMeasurementUnitInches;
    trace(@"unit", unitInfo(unit));
    [self traceAssumptions];
    if ([self.request[@"command"] isEqual:@"capabilities"]) [self reportCapabilities];
    else [self startScan];
}

// Where this scanner differs from what the bridge assumes from the V600 (ICA driver 5.8.23).
// "v600" is what the V600 does; "here" is this scanner; "same" is left out when the V600's
// own value was never recorded.
- (void)assume:(NSString *)name v600:(id)v600 here:(id)here same:(NSNumber *)same {
    NSMutableDictionary *line = [@{@"name": name, @"v600": orNull(v600), @"here": orNull(here)} mutableCopy];
    if (same) line[@"same"] = same;
    trace(@"assumption", line);
}

- (void)traceAssumptions {
    if (!gTrace) return;
    ICScannerFunctionalUnit *unit = self.unit;
    NSArray *units = self.scanner.availableFunctionalUnitTypes ?: @[];
    NSArray *v600Units = @[@(ICScannerFunctionalUnitTypeFlatbed), @(ICScannerFunctionalUnitTypePositiveTransparency),
                           @(ICScannerFunctionalUnitTypeNegativeTransparency)];
    [self assume:@"functional units offered" v600:v600Units here:units same:@([units isEqual:v600Units])];
    [self assume:@"film unit used" v600:@"positive transparency" here:unitName(unit.type)
            same:@(unit.type == ICScannerFunctionalUnitTypePositiveTransparency)];
    BOOL sixteen = [unit.supportedBitDepths containsIndex:16];
    [self assume:@"16-bit film scans offered" v600:@YES here:@(sixteen) same:@(sixteen)];
    NSMutableArray *found = [NSMutableArray array], *missing = [NSMutableArray array], *others = [NSMutableArray array];
    for (NSString *name in offFeatureNames()) [(vendorFeature(unit, name) ? found : missing) addObject:name];
    for (ICScannerFeature *feature in unit.vendorFeatures)
        if (![offFeatureNames() containsObject:feature.internalName ?: @""]) [others addObject:feature.internalName ?: @"?"];
    [self assume:@"driver retouching features switched off by name" v600:offFeatureNames() here:found
            same:@(missing.count == 0)];
    [self assume:@"other driver features (left as the driver sets them)" v600:nil here:others same:nil];
    id documentType = [unit respondsToSelector:@selector(documentType)] ? [unit valueForKey:@"documentType"] : nil;
    [self assume:@"document type (never read or set by this bridge)" v600:nil here:jsonValue(documentType) same:nil];
    [self assume:@"optical resolution" v600:@6400 here:@(MAX(unit.nativeXResolution, unit.nativeYResolution)) same:nil];
}

- (void)reportCapabilities {
    ICScannerFunctionalUnit *unit = self.unit;
    NSMutableDictionary *raw = [self baseCapabilities];
    if (!self.flatbed) raw[@"film_supported"] = @YES;   // a flatbed reply describes the flatbed and leaves this out
    raw[@"width"] = @{@"current": @(unit.physicalSize.width)};
    raw[@"height"] = @{@"current": @(unit.physicalSize.height)};
    // Above the optical resolution the driver only interpolates.
    NSUInteger optical = MAX(unit.nativeXResolution, unit.nativeYResolution);
    NSUInteger low = unit.supportedResolutions.firstIndex, high = unit.supportedResolutions.lastIndex;
    if (optical > 0 && optical < high) high = optical;
    // The driver's own list, up to the optical resolution, when it is a list and not a range written
    // out value by value (a caller can prefer it to its own standard values).
    NSMutableArray *offered = [NSMutableArray array];
    [unit.supportedResolutions enumerateIndexesUsingBlock:^(NSUInteger value, BOOL *stop) {
        if (!optical || value <= optical) [offered addObject:@(value)];
    }];
    raw[@"frame_xresolution"] = offered.count && offered.count <= kMaxListedResolutions
        ? @{@"minimum": @(low), @"maximum": @(high), @"values": offered} : @{@"minimum": @(low), @"maximum": @(high)};
    raw[@"optical_resolution"] = @(optical);
    NSMutableArray *preferred = [NSMutableArray array];
    [unit.preferredResolutions enumerateIndexesUsingBlock:^(NSUInteger value, BOOL *stop) { [preferred addObject:@(value)]; }];
    raw[@"preferred_resolutions"] = preferred;
    NSMutableArray *depths = [NSMutableArray array];
    [unit.supportedBitDepths enumerateIndexesUsingBlock:^(NSUInteger value, BOOL *stop) { [depths addObject:@(value)]; }];
    raw[@"bit_depths"] = depths;
    raw[@"unit_type"] = @(unit.type);
    NSMutableArray *features = [NSMutableArray array];
    for (ICScannerFeature *feature in unit.vendorFeatures) [features addObject:feature.internalName ?: @"?"];
    raw[@"vendor_features"] = features;
    // What another model may do differently.
    raw[@"resolution_ranges"] = indexRanges(unit.supportedResolutions);
    if ([unit respondsToSelector:@selector(documentType)]) raw[@"document_type"] = jsonValue([unit valueForKey:@"documentType"]);
    if ([unit respondsToSelector:@selector(supportedDocumentTypes)]) {
        id types = [unit valueForKey:@"supportedDocumentTypes"];
        raw[@"supported_document_types"] = [types isKindOfClass:NSIndexSet.class] ? indexList(types, 64) : jsonValue(types);
    }
    [self finishWithResult:raw];
}

#pragma mark Scanning

static ICScannerFeature *vendorFeature(ICScannerFunctionalUnit *unit, NSString *name) {
    for (ICScannerFeature *feature in unit.vendorFeatures) if ([feature.internalName isEqual:name]) return feature;
    return nil;
}

- (void)startScan {
    ICScannerFunctionalUnit *unit = self.unit;
    NSDictionary *req = self.request;
    double dpi = [req[@"dpi"] doubleValue];
    self.bitDepth = [req[@"bit_depth"] intValue] == 16 ? 16 : 8;
    BOOL strict = [req[@"strict_resolution"] boolValue];
    NSArray *wanted = [req[@"region_inches"] isKindOfClass:NSArray.class] ? req[@"region_inches"] : nil;
    double width = unit.physicalSize.width, height = unit.physicalSize.height;
    double l = wanted ? [wanted[0] doubleValue] : 0, t = wanted ? [wanted[1] doubleValue] : 0;
    double r = wanted ? [wanted[2] doubleValue] : width, b = wanted ? [wanted[3] doubleValue] : height;
    NSMutableArray *warnings = [NSMutableArray array];
    if (unit.type == ICScannerFunctionalUnitTypeNegativeTransparency)
        [warnings addObject:@"This scanner's driver offers only its negative film unit, which may develop the film itself. "
                            @"If the preview looks like a positive, choose Film type: Positive / slide."];
    if (![unit.supportedBitDepths containsIndex:self.bitDepth]) {
        if (self.bitDepth == 16) [warnings addObject:@"This driver did not accept 16-bit acquisition; scanned at 8 bits per channel instead."];
        self.bitDepth = 8;
    }
    // Leave the picture to the caller: no driver sharpening, descreening or retouching.
    // (The trace notes each one switched off, and each one this driver does not have
    // under the V600's name or has as another kind of setting, which stays as it is.)
    NSMutableArray *off = [NSMutableArray array], *notOff = [NSMutableArray array];
    for (NSString *name in @[@"VF_UNSHARPMASK", @"VF_DESCREEN", @"VF_BACKLIGHTCORRECTION", @"VF_DUSTREMOVAL"]) {
        ICScannerFeature *feature = vendorFeature(unit, name);
        if ([feature isKindOfClass:ICScannerFeatureEnumeration.class]) {
            id before = jsonValue(((ICScannerFeatureEnumeration *)feature).currentValue);
            ((ICScannerFeatureEnumeration *)feature).currentValue = @0;
            [off addObject:@{@"name": name, @"was": before, @"now": jsonValue(((ICScannerFeatureEnumeration *)feature).currentValue)}];
        } else {
            [notOff addObject:@{@"name": name, @"why": feature ? [NSString stringWithFormat:@"kind %ld", (long)feature.type] : @"missing"}];
        }
    }
    ICScannerFeature *restore = vendorFeature(unit, @"VF_COLORRESTORATION");
    if ([restore isKindOfClass:ICScannerFeatureBoolean.class]) {
        BOOL before = ((ICScannerFeatureBoolean *)restore).value;
        ((ICScannerFeatureBoolean *)restore).value = NO;
        [off addObject:@{@"name": @"VF_COLORRESTORATION", @"was": @(before), @"now": @(((ICScannerFeatureBoolean *)restore).value)}];
    } else {
        [notOff addObject:@{@"name": @"VF_COLORRESTORATION",
                            @"why": restore ? [NSString stringWithFormat:@"kind %ld", (long)restore.type] : @"missing"}];
    }
    self.featuresOff = [off valueForKey:@"name"];
    self.featuresMissing = [notOff valueForKey:@"name"];

    unit.pixelDataType = ICScannerPixelDataTypeRGB;
    unit.bitDepth = self.bitDepth;
    unit.resolution = (NSUInteger)llround(dpi);
    unit.scanArea = NSMakeRect(l, t, r - l, b - t);

    // Read back what the driver accepted.
    NSRect area = unit.scanArea;
    double actualDpi = unit.resolution;
    double al = NSMinX(area), at = NSMinY(area), ar = NSMaxX(area), ab = NSMaxY(area);
    trace(@"set", @{@"asked": @{@"dpi": @(dpi), @"bit_depth": @(self.bitDepth), @"area": @[@(l), @(t), @(r), @(b)],
                                @"pixel_data_type": @(ICScannerPixelDataTypeRGB), @"strict": @(strict)},
                    @"accepted": @{@"dpi": @(actualDpi), @"bit_depth": @(unit.bitDepth), @"area": rectArray(area),
                                   @"pixel_data_type": @(unit.pixelDataType)},
                    @"features_off": off, @"features_not_off": notOff, @"warnings": warnings});
    if (!(ar > al && ab > at)) { [self failWith:@"The driver returned an empty scan area." code:@"scan_area"]; return; }
    if (strict && fabs(actualDpi - dpi) > kDpiTolerance) {
        // A frame scan at a resolution the driver does not list comes back at another one; refused as "area too
        // large" it would send a caller into smaller and smaller areas, so it says what it is. Only here, after the
        // driver's read-back: any DPI the driver accepts still scans.
        // (A scan that is not strict still lets the driver adjust, and warns.)
        NSIndexSet *listed = unit.supportedResolutions;
        if (listed.count && ![listed containsIndex:(NSUInteger)llround(dpi)]) {
            trace(@"resolution_not_listed", @{@"dpi": @(dpi), @"accepted": @(actualDpi), @"listed": indexRanges(listed)});
            [self failWith:[NSString stringWithFormat:@"This scanner's driver does not offer %g DPI. Choose another resolution.", dpi]
                      code:nil];
            return;
        }
        [self failWith:[NSString stringWithFormat:@"The driver cannot scan this area at %g DPI (accepted %g DPI). A smaller area is required.", dpi, actualDpi] code:@"scan_area"];
        return;
    }
    if (strict && wanted && (al > l + kLayoutTolerance || at > t + kLayoutTolerance || ar < r - kLayoutTolerance || ab < b - kLayoutTolerance)) {
        [self failWith:@"The driver clipped the requested scan area. A smaller area is required." code:@"scan_area"];
        return;
    }
    if ((ar - al) * (ab - at) * actualDpi * actualDpi > kMaxPixels) {
        [self failWith:@"Selected scan area exceeds 115 megapixels. It must be split into smaller scans." code:@"scan_area"];
        return;
    }
    if (fabs(actualDpi - dpi) > kDpiTolerance)
        [warnings addObject:[NSString stringWithFormat:@"The driver adjusted requested %g DPI to %g DPI.", dpi, actualDpi]];
    self.dpi = actualDpi;
    self.region = @[@(al), @(at), @(ar), @(ab)];
    self.width = 0;
    self.height = 0;
    self.bytesPerPixel = self.bitDepth == 16 ? 6 : 3;
    NSString *base = req[@"output_path"];
    self.outputPath = [[base stringByDeletingPathExtension] stringByAppendingPathExtension:self.bitDepth == 16 ? @"rgb16" : @"rgb8"];
    self.output = fopen(self.outputPath.fileSystemRepresentation, "w+b");
    if (!self.output) { [self failWith:@"The scan could not be written to a temporary file." code:nil]; return; }
    self.pendingResult = @{@"warnings": warnings};
    self.scanner.transferMode = ICScannerTransferModeMemoryBased;
    // About 100 rows of a 3,200 DPI 35 mm frame per band: often enough to watch
    // the capture arrive without flooding the caller.
    self.scanner.maxMemoryBandSize = 2 << 20;
    self.started = [NSDate date];
    self.scanning = YES;
    [self progress:0.05 message:self.flatbed ? @"Warming scanner and scanning" : @"Warming scanner and scanning film" detail:nil];
    trace(@"scan_requested", @{@"transfer_mode": @"memory", @"max_band_bytes": @(self.scanner.maxMemoryBandSize)});
    self.scanAsked = now();
    memset(gLevels, 0, sizeof gLevels);
    gLevelSamples = 0;
    self.copies = [[CopyWatch alloc] initWithFolder:NSTemporaryDirectory() driver:self.scanner.modulePath];
    [self.scanner requestScan];
}

// The first bands, then one every five seconds, the last one and anything irregular.
- (void)traceBand:(ICScannerBandData *)data irregular:(NSString *)irregular {
    BOOL first = self.tracedBands < 3, last = self.rowsWritten >= self.height && self.height;
    BOOL due = now() - self.lastBandTraced >= 5;
    if (irregular) {
        if (self.bandIrregularities >= 20) return;
        self.bandIrregularities += 1;
    } else if (!first && !last && !due) {
        return;
    }
    self.tracedBands += 1;
    self.lastBandTraced = now();
    NSMutableDictionary *line = [@{@"i": @(self.bands), @"start": @(data.dataStartRow), @"rows": @(data.dataNumRows),
                                   @"bytes_per_row": @(data.bytesPerRow), @"data_size": @(data.dataSize),
                                   @"full": @[@(data.fullImageWidth), @(data.fullImageHeight)],
                                   @"components": @(data.numComponents), @"bits": @(data.bitsPerComponent),
                                   @"bits_per_pixel": @(data.bitsPerPixel), @"big_endian": @(data.isBigEndian),
                                   @"pixel_data_type": @(data.pixelDataType), @"rows_written": @(self.rowsWritten),
                                   @"seconds": rounded(now() - self.scanAsked, 2)} mutableCopy];
    if (self.bands == 0) line[@"color_profile"] = data.colorSyncProfilePath ?: @"";
    if (irregular) line[@"irregular"] = irregular;
    trace(@"band", line);
}

static void sampleLevels(const uint8_t *row, NSUInteger width, NSUInteger bits, BOOL bigEndian) {
    for (NSUInteger x = 0; x < width; x += 16) {
        for (int c = 0; c < 3; c++) {
            unsigned high;
            if (bits == 16) {
                uint16_t v = ((const uint16_t *)row)[x * 3 + c];
                v = bigEndian ? CFSwapInt16BigToHost(v) : CFSwapInt16LittleToHost(v);
                high = v >> 8;
            } else {
                high = row[x * 3 + c];
            }
            gLevels[c][high] += 1;
        }
        gLevelSamples += 1;
    }
}

// Per channel: the 1st, 50th and 99th percentile and the share at the very top and bottom,
// on a 0 to 255 scale. A preview through which no light came has its 99th percentile low.
static NSDictionary *levelSummary(void) {
    if (!gLevelSamples) return @{@"samples": @0};
    NSMutableArray *p1 = [NSMutableArray array], *p50 = [NSMutableArray array], *p99 = [NSMutableArray array];
    NSMutableArray *dark = [NSMutableArray array], *clipped = [NSMutableArray array];
    for (int c = 0; c < 3; c++) {
        uint64_t total = 0, seen = 0;
        for (int i = 0; i < 256; i++) total += gLevels[c][i];
        int marks[3] = {-1, -1, -1};
        double wanted[3] = {0.01, 0.5, 0.99};
        for (int i = 0; i < 256; i++) {
            seen += gLevels[c][i];
            for (int k = 0; k < 3; k++) if (marks[k] < 0 && seen >= wanted[k] * total) marks[k] = i;
        }
        [p1 addObject:@(marks[0])]; [p50 addObject:@(marks[1])]; [p99 addObject:@(marks[2])];
        [dark addObject:rounded((double)(gLevels[c][0] + gLevels[c][1]) / MAX(total, 1), 3)];
        [clipped addObject:rounded((double)gLevels[c][255] / MAX(total, 1), 3)];
    }
    return @{@"samples": @(gLevelSamples), @"p1": p1, @"p50": p50, @"p99": p99, @"dark_share": dark, @"clipped_share": clipped};
}

- (void)scannerDevice:(ICScannerDevice *)scanner didScanToBandData:(ICScannerBandData *)data {
    [self.copies lookAtOwnFiles];
    if (self.finished || !self.output) return;
    NSUInteger width = data.fullImageWidth, height = data.fullImageHeight;
    NSUInteger components = data.numComponents, bits = data.bitsPerComponent;
    if (components != 3 || (bits != 8 && bits != 16) || bits != (NSUInteger)self.bitDepth) {
        [self traceBand:data irregular:@"unexpected format"];
        [self.scanner cancelScan];
        [self failWith:[NSString stringWithFormat:@"The driver sent an unexpected image format (%lu components, %lu bits). Expected RGB at %d bits.",
                        (unsigned long)components, (unsigned long)bits, self.bitDepth] code:nil];
        return;
    }
    if (width == 0 || height == 0 || width * height > 120000000) {
        [self traceBand:data irregular:@"invalid dimensions"];
        [self.scanner cancelScan];
        [self failWith:@"Driver returned invalid image dimensions." code:nil];
        return;
    }
    NSString *irregular = nil;
    if (self.width && (width != self.width || height != self.height)) irregular = @"image size changed";
    else if (data.dataStartRow != self.bandEnd) irregular = data.dataStartRow > self.bandEnd ? @"rows skipped" : @"rows repeated";
    if (!self.width) { self.width = width; self.height = height; self.firstBand = [NSDate date]; }
    NSUInteger rowBytes = width * self.bytesPerPixel;
    NSUInteger start = data.dataStartRow, rows = data.dataNumRows;
    const uint8_t *bytes = data.dataBuffer.bytes;
    if (!bytes || data.bytesPerRow < rowBytes || data.dataSize < rows * data.bytesPerRow - (data.bytesPerRow - rowBytes)) {
        [self traceBand:data irregular:@"incomplete band"];
        [self.scanner cancelScan];
        [self failWith:@"The driver sent an incomplete band of image data." code:nil];
        return;
    }
    fseeko(self.output, (off_t)(start * rowBytes), SEEK_SET);
    NSMutableData *row = [NSMutableData dataWithLength:rowBytes];
    for (NSUInteger y = 0; y < rows && start + y < height; y++) {
        const uint8_t *source = bytes + y * data.bytesPerRow;
        if ((start + y) % 8 == 0) sampleLevels(source, width, bits, data.isBigEndian);
        if (bits == 16 && data.isBigEndian) {
            uint16_t *target = row.mutableBytes;
            const uint16_t *words = (const uint16_t *)source;
            for (NSUInteger i = 0; i < width * 3; i++) target[i] = CFSwapInt16BigToHost(words[i]);
            fwrite(row.bytes, 1, rowBytes, self.output);
        } else {
            fwrite(source, 1, rowBytes, self.output);
        }
    }
    fflush(self.output);
    self.rowsWritten = MAX(self.rowsWritten, MIN(height, start + rows));
    if (self.bands == 0) {
        self.colorProfile = data.colorSyncProfilePath;
        self.bandBits = bits;
        self.bandBigEndian = data.isBigEndian;
    }
    [self traceBand:data irregular:irregular];
    self.bandEnd = start + rows;
    self.bands += 1;
    self.largestBand = MAX(self.largestBand, rows);
    BOOL last = self.rowsWritten >= height;
    if (last || !self.lastProgress || -self.lastProgress.timeIntervalSinceNow >= 0.2) {
        self.lastProgress = [NSDate date];
        double fraction = 0.1 + 0.85 * (double)self.rowsWritten / (double)height;
        [self progress:fraction message:[self scanningText] detail:nil];
        if (self.bitDepth == 16)
            emit(@{@"event": @"rows", @"path": self.outputPath, @"width": @(width), @"height": @(height),
                   @"rows": @(self.rowsWritten), @"region_inches": self.region});
    }
}

- (void)scannerDevice:(ICScannerDevice *)scanner didCompleteScanWithError:(NSError *)error {
    if (self.finished) return;
    trace(@"scan_complete", @{@"error": errorInfo(error), @"cancel_requested": @(self.cancelRequested),
                              @"rows_written": @(self.rowsWritten), @"height": @(self.height), @"width": @(self.width),
                              @"bands": @(self.bands), @"seconds": rounded(now() - self.scanAsked, 2),
                              @"levels": levelSummary()});
    self.scanning = NO;
    if (error && !self.driverError) self.driverError = error;
    if (self.cancelRequested) { [self failWith:@"Scan cancelled." code:@"cancelled"]; return; }
    if (error) { [self failWith:[NSString stringWithFormat:@"The scanner stopped with an error: %@", error.localizedDescription] code:nil]; return; }
    if (!self.width || self.rowsWritten < self.height) {
        [self failWith:[NSString stringWithFormat:@"The scanner sent %lu of %lu rows.", (unsigned long)self.rowsWritten, (unsigned long)self.height] code:nil];
        return;
    }
    fclose(self.output);
    self.output = NULL;
    double elapsed = -self.started.timeIntervalSinceNow;
    NSMutableDictionary *result = [@{
        @"path": self.outputPath, @"transfer_format": self.bitDepth == 16 ? @"rgb16le" : @"rgb8",
        @"region_inches": self.region, @"dpi": @(self.dpi), @"width": @(self.width), @"height": @(self.height),
        @"bit_depth": @(self.bitDepth), @"gamma": [NSNull null], @"warnings": self.pendingResult[@"warnings"] ?: @[],
        @"ice_requested": @NO, @"ice_applied": @NO, @"ice_evidence": [NSNull null],
        @"output_inverted": @NO, @"positive_transparency": self.unit.type == ICScannerFunctionalUnitTypePositiveTransparency ? @YES : @NO,
        @"transfer_info": @{@"bridge": @"ica", @"bands": @(self.bands), @"max_rows_per_band": @(self.largestBand),
                            @"seconds": @(round(elapsed * 100) / 100),
                            @"seconds_to_first_band": @(self.firstBand ? round([self.firstBand timeIntervalSinceDate:self.started] * 100) / 100 : 0),
                            @"driver": moduleVersion(self.scanner),
                            // What differs between models, for a caller's log.
                            @"unit": unitName(self.unit.type), @"bits_per_component": @(self.bandBits),
                            @"big_endian": @(self.bandBigEndian),
                            @"color_profile": self.colorProfile.lastPathComponent ?: @"",
                            @"features_off": self.featuresOff ?: @[], @"features_not_off": self.featuresMissing ?: @[],
                            @"levels_p99": levelSummary()[@"p99"] ?: @[]},
    } mutableCopy];
    [self finishWithResult:result];
}

@end

int main(int argc, const char *argv[]) {
    // When the program that started this one goes away, the next line written to it would end this process at once
    // (SIGPIPE), before tick has cancelled the scan and exitNow has removed its copy. Ignored, the write just fails.
    signal(SIGPIPE, SIG_IGN);
    @autoreleasepool {
        char line[65536];
        if (!fgets(line, sizeof line, stdin)) { emit(@{@"event": @"error", @"message": @"No request."}); return 1; }
        NSData *data = [NSData dataWithBytes:line length:strlen(line)];
        NSDictionary *request = [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
        if (![request isKindOfClass:NSDictionary.class]) { emit(@{@"event": @"error", @"message": @"Unreadable request."}); return 1; }
        NSString *command = request[@"command"];
        openTrace(request);
        if ([command isEqual:@"trace_test"]) {
            // For tests: the trace's own behaviour, with no scanner and no device browser.
            // A value JSON cannot hold, then a wait the test ends with SIGTERM (at most 10 s).
            trace(@"unwritable_value", @{@"value": @(NAN)});
            trace(@"waiting", @{@"for": @"SIGTERM"});
            double until = now() + MIN(10.0, MAX(0.0, [request[@"seconds"] doubleValue]));
            while (now() < until) usleep(10000);
            closeTrace(@{@"ok": @YES});
            emit(@{@"event": @"result", @"data": @{}});
            return 0;
        }
        if ([command isEqual:@"name_test"]) {
            // For tests: which of these names a renamed scanner would be found under. No scanner, no device browser.
            NSArray *names = [request[@"names"] isKindOfClass:NSArray.class] ? request[@"names"] : @[];
            closeTrace(@{@"ok": @YES});
            emit(@{@"event": @"result", @"data": @(renamedIndex(request[@"wanted"], names))});
            return 0;
        }
        if (![@[@"list", @"capabilities", @"scan"] containsObject:command ?: @""]) {
            closeTrace(@{@"ok": @NO, @"code": @"refused", @"message": @"Unknown bridge command."});
            emit(@{@"event": @"error", @"message": @"Unknown bridge command."});
            return 1;
        }
        if ([command isEqual:@"scan"] && [request[@"ice"] boolValue]) {
            closeTrace(@{@"ok": @NO, @"code": @"refused", @"message": @"Digital ICE is not available on a Mac."});
            emit(@{@"event": @"error", @"message": @"Digital ICE is not available on a Mac. Scan with ICE off."});
            return 1;
        }
        // "unit": absent or "film" is the film unit, as before the field existed; "flatbed" is the glass.
        id unit = request[@"unit"];
        if (([command isEqual:@"capabilities"] || [command isEqual:@"scan"]) && unit
            && !([unit isEqual:@"film"] || [unit isEqual:@"flatbed"])) {
            NSString *message = @"Unknown unit. Ask for \"film\" or \"flatbed\", or leave unit out for film.";
            closeTrace(@{@"ok": @NO, @"code": @"refused", @"message": message});
            emit(@{@"event": @"error", @"message": message});
            return 1;
        }
        static Bridge *bridge;
        bridge = [Bridge new];
        bridge.request = request;
        bridge.flatbed = [unit isEqual:@"flatbed"];
        [bridge start];
        [[NSRunLoop mainRunLoop] run];
    }
    return 0;
}
