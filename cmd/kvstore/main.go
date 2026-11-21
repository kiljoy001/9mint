package main

import (
	"flag"
	"fmt"
	"os"

	"github.com/kiljoy001/9mint/abci/example/kvstore"
	"github.com/kiljoy001/9mint/abci/server"
	"github.com/kiljoy001/9mint/libs/log"
)

func main() {
	addr := flag.String("addr", "tcp://127.0.0.1:26658", "ABCI server address")
	flag.Parse()

	app := kvstore.NewApplication()
	srv, err := server.NewServer(*addr, "socket", app)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	srv.SetLogger(log.NewTMLogger(log.NewSyncWriter(os.Stdout)))
	if err := srv.Start(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer srv.Stop()

	fmt.Println("kvstore ABCI listening on", *addr)
	select {}
}
