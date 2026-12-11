/* GRIT AI Office: the app's own small start program. macOS treats an app whose start file is a script as an Intel
   app (and may ask Apple-chip Macs to install Rosetta), so the build compiles this for the Mac's own chip.
   It runs the bundled Python with the office launcher: Contents/Resources/python/bin/python3 app/packaging/launcher.py */
#include <libgen.h>
#include <limits.h>
#include <mach-o/dyld.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char *argv[]) {
    char exe[PATH_MAX], real[PATH_MAX], res[PATH_MAX], py[PATH_MAX], script[PATH_MAX];
    uint32_t size = sizeof(exe);
    if (_NSGetExecutablePath(exe, &size) != 0 || !realpath(exe, real)) return 1;
    char *dir = dirname(real);                                   /* …/Contents/MacOS */
    snprintf(res, sizeof(res), "%s/../Resources", dir);
    snprintf(py, sizeof(py), "%s/python/bin/python3", res);
    snprintf(script, sizeof(script), "%s/app/packaging/launcher.py", res);
    setenv("PYTHONDONTWRITEBYTECODE", "1", 1);
    char **args = calloc((size_t)argc + 2, sizeof(char *));
    if (!args) return 1;
    args[0] = py;
    args[1] = script;
    for (int i = 1; i < argc; i++) args[i + 1] = argv[i];
    execv(py, args);
    perror("GRIT AI Office could not start its Python");
    return 1;
}
