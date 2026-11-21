//go:build plan9
// +build plan9

package afero

import "syscall"

// Plan 9 has no EBADF.  EINVAL is the closest invented error.
var BADFD = syscall.EINVAL
