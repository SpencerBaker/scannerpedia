// Tests what the connector deletes, and above all what it must not (CopyWatch in ica_bridge.m), with made-up
// files in a folder of its own. No scanner, no pictures. Run by tests/test_mac_connector.py.
#define main bridge_main
#include "ica_bridge.m"
#undef main

static NSString *gFolder, *gOwnDriver;
static int gFailed;
static const CopyExpected kAsked = {300, 300, 14, 300, 8};
static const off_t kWhole = 112 + 300 * 300 * 3;

static NSString *newName(void) { return [NSUUID.UUID.UUIDString stringByAppendingString:@".ica"]; }
static NSString *at(NSString *name) { return [gFolder stringByAppendingPathComponent:name]; }
static BOOL there(NSString *name) { struct stat s; return lstat(at(name).fileSystemRepresentation, &s) == 0; }

// A file as the driver writes it. Returned open for writing: this process plays the driver.
static int put(NSString *name, off_t size, uint32_t width, uint32_t dpi, uint32_t bits) {
    int fd = open(at(name).fileSystemRepresentation, O_RDWR | O_CREAT | O_EXCL, 0644);
    CopyHeader h = {112, 1, width, 300, width * 3 * bits / 8, 3, bits, bits * 3, 1, 0, 1, dpi};
    if (size >= 112) pwrite(fd, &h, sizeof h, 0);
    ftruncate(fd, size);
    return fd;
}
static int whole(NSString *name) { return put(name, kWhole, 300, 300, 8); }
static CopyWatch *watch(NSString *driver) { return [[CopyWatch alloc] initWithFolder:gFolder driver:driver]; }

static void check(NSString *what, NSDictionary *got, int removed, long long bytes, int left, BOOL others) {
    BOOL ok = others && [got[@"removed"] intValue] == removed && [got[@"removed_bytes"] longLongValue] == bytes && [got[@"left"] intValue] == left;
    printf("%s %s\n", ok ? "ok  " : "FAIL", what.UTF8String);
    if (!ok) { gFailed += 1; printf("     removed %s, bytes %s, left %s, files as expected: %d\n", [got[@"removed"] description].UTF8String,
                                    [got[@"removed_bytes"] description].UTF8String, [got[@"left"] description].UTF8String, others); }
    for (NSString *name in [NSFileManager.defaultManager contentsOfDirectoryAtPath:gFolder error:nil]) unlink(at(name).fileSystemRepresentation);
}

int main(int argc, const char *argv[]) { @autoreleasepool {
    char folder[] = "/tmp/copies_test_XXXXXX", real[PATH_MAX], program[PROC_PIDPATHINFO_MAXSIZE];
    gFolder = @(realpath(mkdtemp(folder), real));
    proc_pidpath(getpid(), program, sizeof program);
    gOwnDriver = @(program).stringByDeletingLastPathComponent;
    NSString *a, *b;
    CopyWatch *w;
    NSDictionary *r;
    int fd, fd2;

    // Proof 1: this process had it open while a band arrived.
    a = newName(); b = newName(); close(whole(b)); w = watch(@"/Applications"); close(whole(a));
    fd = open(at(a).fileSystemRepresentation, O_RDONLY); [w lookAtOwnFiles]; close(fd);
    r = [w removeExpecting:kAsked];
    check(@"the file the bands were read from is removed, an older one stays", r, 1, kWhole, 0, !there(a) && there(b));

    a = newName(); b = newName(); w = watch(gOwnDriver); close(whole(a)); fd2 = whole(b);
    fd = open(at(a).fileSystemRepresentation, O_RDONLY); [w look]; [w lookAtOwnFiles]; close(fd);
    r = [w removeExpecting:kAsked]; close(fd2);
    check(@"another program's file made during the scan stays", r, 1, kWhole, 0, !there(a) && there(b));

    a = newName(); close(whole(a)); w = watch(gOwnDriver);
    fd = open(at(a).fileSystemRepresentation, O_RDONLY); [w look]; [w lookAtOwnFiles]; close(fd);
    r = [w removeExpecting:kAsked];
    check(@"a file from before the scan stays, even if this process opens it", r, 0, 0, 0, there(a));

    a = newName(); w = watch(@"/Applications"); close(whole(a));
    fd = open(at(a).fileSystemRepresentation, O_RDONLY); [w lookAtOwnFiles]; close(fd);
    unlink(at(a).fileSystemRepresentation); fd2 = whole(newName()); close(whole(a)); close(fd2);
    r = [w removeExpecting:kAsked];
    check(@"a file put in its place under the same name stays", r, 0, 0, 1, there(a));

    // Proof 2: no band; the driver was seen with the only new file.
    off_t sizes[] = {0, 112, 112 + 4096, kWhole};
    for (int i = 0; i < 4; i++) {
        a = newName(); b = newName(); close(whole(b)); w = watch(gOwnDriver); fd = put(a, sizes[i], 300, 300, 8); [w look]; close(fd);
        r = [w removeExpecting:kAsked];
        check([NSString stringWithFormat:@"no band: the driver's file of %lld bytes is removed", sizes[i]], r, 1, sizes[i], 0, !there(a) && there(b));
    }

    a = newName(); w = watch(@"/Applications"); fd = whole(a); [w look]; close(fd);
    check(@"no band: a file another program held stays", [w removeExpecting:kAsked], 0, 0, 1, there(a));

    a = newName(); w = watch(gOwnDriver); close(whole(a)); [w look];
    check(@"no band: a file nobody was seen holding stays", [w removeExpecting:kAsked], 0, 0, 1, there(a));

    a = newName(); w = watch(gOwnDriver); fd = whole(a); [w look];
    r = [w removeExpecting:kAsked]; close(fd);
    check(@"no band: a file still open stays", r, 0, 0, 1, there(a));

    a = newName(); b = newName(); w = watch(gOwnDriver); fd = whole(a); fd2 = whole(b); [w look]; close(fd); close(fd2);
    check(@"no band: of two new files neither is removed", [w removeExpecting:kAsked], 0, 0, 2, there(a) && there(b));

    struct { const char *what; off_t size; uint32_t width, dpi, bits; } other[] = {
        {"another size of picture", 112 + 600 * 300 * 3, 600, 300, 8}, {"another resolution", kWhole, 300, 600, 8},
        {"another bit depth", 112 + 300 * 300 * 6, 300, 300, 16}, {"more bytes than its header says", kWhole + 1, 300, 300, 8},
        {"half a header", 50, 300, 300, 8}};
    for (int i = 0; i < 5; i++) {
        a = newName(); w = watch(gOwnDriver); fd = put(a, other[i].size, other[i].width, other[i].dpi, other[i].bits); [w look]; close(fd);
        check([NSString stringWithFormat:@"no band: a file with %s stays", other[i].what], [w removeExpecting:kAsked], 0, 0, 1, there(a));
    }

    a = newName(); w = watch(gOwnDriver); fd = whole(@"target"); symlink("target", at(a).fileSystemRepresentation); [w look]; close(fd);
    check(@"no band: a link and what it points to stay", [w removeExpecting:kAsked], 0, 0, 1, there(a) && there(@"target"));

    a = newName(); w = watch(gOwnDriver); fd = whole(a); link(at(a).fileSystemRepresentation, at(@"second").fileSystemRepresentation); [w look]; close(fd);
    check(@"no band: a file with a second link stays", [w removeExpecting:kAsked], 0, 0, 1, there(a) && there(@"second"));

    w = watch(gOwnDriver); fd = whole(@"photo.ica"); fd2 = whole([NSUUID.UUID.UUIDString stringByAppendingString:@".tiff"]); [w look]; close(fd); close(fd2);
    check(@"files with other names are not looked at", [w removeExpecting:kAsked], 0, 0, 0, there(@"photo.ica"));

    w = watch(gOwnDriver);
    check(@"nothing appeared: nothing removed", [w removeExpecting:kAsked], 0, 0, 0, YES);

    rmdir(gFolder.fileSystemRepresentation);
    double t = now(); a = nil;
    w = [[CopyWatch alloc] initWithFolder:NSTemporaryDirectory() driver:gOwnDriver];
    for (int i = 0; i < 10; i++) { [w names]; [w driverHolds:@"none"]; }
    fprintf(stderr, "one look at the real temporary folder: %.1f ms\n", (now() - t) * 100);
    printf("%d failed\n", gFailed);
    return gFailed ? 1 : 0;
} }
