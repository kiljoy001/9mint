//go:build plan9
// +build plan9

package pq

// Plan 9 has no POSIX permission bits to check.
func sslKeyPermissions(string) error { return nil }
