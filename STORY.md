# Case File 5: ConfigVault

Every real upgradeable-proxy pattern Wren has ever audited guards its
one-time setup function with an `initialized` flag, set the instant
that function runs, checked the instant it's called again. Ledgerfall
Labs' `ConfigVault` has the one-time setup function. It never got the
flag.

Nobody ever called `initialize` a second time in two years of
production use, so nobody ever noticed it was still just an ordinary
public function, open to absolutely anyone, that happens to also
decide who owns the contract.
