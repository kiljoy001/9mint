package psql

import (
	"github.com/kiljoy001/9mint/state/indexer"
	"github.com/kiljoy001/9mint/state/txindex"
)

var (
	_ indexer.BlockIndexer = BackportBlockIndexer{}
	_ txindex.TxIndexer    = BackportTxIndexer{}
)
