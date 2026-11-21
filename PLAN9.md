# 9mint: Tendermint on Plan 9

9mint is a maintained fork of classic Tendermint Core **v0.34.24**.  It is the
replication/ordering state engine for secstore2, and it runs natively on
Alpine and on 9front.

- Repository: <https://github.com/kiljoy001/9mint>
- Module path: `github.com/kiljoy001/9mint`
- Engine/config/ABCI protocol: unchanged from Tendermint v0.34
- Binary: built from `cmd/tendermint` (`go build -o 9mint ./cmd/tendermint`)
- Vendor tree: committed, so a build needs no network and no patch step

## Verified on 9front

- Go 1.27.4 `plan9/amd64` (official tarball) builds and runs.
- The node starts as a single validator, commits blocks, connects to an ABCI
  app over the socket transport, and serves the RPC.
- A transaction submitted with `broadcast_tx_commit` was delivered to the
  kvstore app at height 23 and read back with `abci_query`.

```
$ ./9mint version
0.34.24
$ ./9mint init --home /tmp/tmhome
...
$ ./kvstore -addr tcp://127.0.0.1:26658 &
$ ./9mint node --home /tmp/tmhome &
...
I[...] This node is a validator  module=consensus addr=C48E...
I[...] Started node  module=main nodeInfo="... Version:0.34.24 ..."
```

## Build on 9front

```
GOROOT=/usr/scott/go
GOPATH=/usr/scott/gopath
GOFLAGS='-mod=vendor'
path=(/usr/scott/go/bin $path)

go build -mod=vendor -o 9mint ./cmd/tendermint
go build -mod=vendor -o kvstore ./cmd/kvstore
```

`GOFLAGS` must be quoted in rc: `-mod=vendor` contains `=`, which rc does not
allow in an unquoted word.

Install the toolchain from the official tarball; no bootstrap is needed on
the target:

```
cd /usr/scott
gunzip < go1.27.4.plan9-amd64.tar.gz | tar x
```

## Plan 9 patches

The engine code needed no changes.  Five dependencies did; the patches are
committed in `vendor/` and reproduced by `scripts/apply-plan9-vendor.py`:

| package | change |
|---|---|
| `spf13/afero` | exclude `const_win_unix.go` on plan9; add `const_plan9.go` with `BADFD = syscall.EINVAL` (Plan 9 has no `EBADF`) |
| `go-kit/log/term` | add `terminal_plan9.go`; `IsTerminal` is always false |
| `rcrowley/go-metrics` | exclude `syslog.go` (no `log/syslog` on plan9) |
| `lib/pq` | exclude `ssl_permissions.go`; add `ssl_plan9.go` returning nil (no POSIX modes to check) |
| `fsnotify` | the unsupported-platform stub gains `Event`, `Op`, and `Watcher.Events/Errors` so viper compiles and `WatchConfig` returns "not supported" |

goleveldb, gogo/protobuf, cobra, ed25519, the P2P stack, and the RPC server
needed no changes.

After a dependency bump, regenerate and reapply:

```
GOPROXY=https://proxy.golang.org,direct go mod tidy
GOPROXY=https://proxy.golang.org,direct go mod vendor
python3 scripts/apply-plan9-vendor.py
```

`go mod vendor` rewrites `vendor/` from the module cache and drops the
patches, so the apply step is not optional.

## Runtime notes

- Use `--home /tmp/tmhome` (or any writable directory).  With no `$HOME`,
  Tendermint defaults to `/.tendermint` and fails on a read-only root.
- Start the ABCI app first, then the node.  The default `proxy_app` is
  `tcp://127.0.0.1:26658`.
- The RPC is `127.0.0.1:26657` by default; keep it local/private.
- On 9front, `hget -p` treats its argument as a path string; use `-P` to send
  a request body on stdin.
- The 9front Go toolchain had no CA bundle here, so module downloads fail
  with `x509: certificate signed by unknown authority`.  That is why the
  vendor tree is built on a machine with working TLS and shipped.

## Differences from upstream

- Module path changed to `github.com/kiljoy001/9mint`.
- `vendor/` is committed (self-contained, reproducible builds).
- The five Plan 9 dependency patches above.
- `cmd/kvstore`: a tiny ABCI demo app for bringing up a node.
- Fork maintenance and Plan 9 notes live here.

The consensus engine, ABCI protocol, config format, RPC, and database choices
are unchanged.
