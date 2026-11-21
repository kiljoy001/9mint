#!/usr/bin/env python3
"""Apply the small Plan 9 patches to the vendored Tendermint v0.34 tree.

Run after `go mod vendor`; that command rewrites vendor/ from the module
cache and drops these files/tags.
"""

import os

V = "vendor"


def read(p):
    with open(os.path.join(V, p)) as f:
        return f.read()


def write(p, s):
    p = os.path.join(V, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(s)


def add_tag(path, tag):
    s = read(path)
    if tag in s:
        return
    write(path, tag + "\n" + s)


add_tag(
    "github.com/spf13/afero/const_win_unix.go",
    "// +build !plan9",
)
write(
    "github.com/spf13/afero/const_plan9.go",
    """//go:build plan9
// +build plan9

package afero

import "syscall"

// Plan 9 has no EBADF.  EINVAL is the closest invented error.
var BADFD = syscall.EINVAL
""",
)

write(
    "github.com/go-kit/log/term/terminal_plan9.go",
    """//go:build plan9
// +build plan9

package term

import "io"

// IsTerminal always returns false on Plan 9 in this build.
func IsTerminal(w io.Writer) bool { return false }
""",
)

add_tag(
    "github.com/rcrowley/go-metrics/syslog.go",
    "//go:build !plan9\n// +build !plan9",
)

p = "github.com/lib/pq/ssl_permissions.go"
s = read(p).replace(
    "//go:build !windows\n// +build !windows\n",
    "//go:build !windows && !plan9\n// +build !windows,!plan9\n",
    1,
)
write(p, s)
write(
    "github.com/lib/pq/ssl_plan9.go",
    """//go:build plan9
// +build plan9

package pq

// Plan 9 has no POSIX permission bits to check.
func sslKeyPermissions(string) error { return nil }
""",
)

p = "github.com/fsnotify/fsnotify/fsnotify_unsupported.go"
s = read(p)
s = s.replace(
    """// Watcher watches a set of files, delivering events to a channel.
type Watcher struct{}""",
    """// Event represents a single file system notification.
type Event struct {
	Name string
	Op   Op
}

// Op describes a set of file operations.
type Op uint32

// Generalized file operations.
const (
	Create Op = 1 << iota
	Write
	Remove
	Rename
	Chmod
)

// Watcher watches a set of files, delivering events to a channel.
type Watcher struct {
	Events chan Event
	Errors chan error
}""",
)
write(p, s)

print("plan9 vendor patches applied")
