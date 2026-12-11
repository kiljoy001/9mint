#!/bin/sh
#
# Invoke Mockery v2 to update generated mocks for the given type.
#
# This script runs a locally-installed "mockery" if available, otherwise it
# runs the published Docker container. This legerdemain is so that the CI build
# and a local build can work off the same script.
#
if ! which mockery ; then
  mockery() {
    docker run --rm -v "$PWD":/w --workdir=/w vektra/mockery:v2.24.0 "$@"
  }
fi

name="$1"
shift

# Mockery derives import aliases from the parent directory when two packages
# have the same name. Here that would produce the invalid identifier
# "9minttypes" for github.com/kiljoy001/9mint/types, which collides with
# github.com/kiljoy001/9mint/proto/tendermint/types. Alias it explicitly.
mockery --disable-version-string --case underscore --name "$name" \
  --replace-type 'github.com/kiljoy001/9mint/types=minttypes:github.com/kiljoy001/9mint/types' \
  "$@"
