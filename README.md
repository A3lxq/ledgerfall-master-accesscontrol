# Ledgerfall Labs -- ConfigVault

![banner](banner.jpeg)

**Difficulty: Master tier.** Fifth box of **Ledgerfall**, a new
8-tier blockchain/smart-contract security game -- a separate ladder
from [The Halcyon Protocol](https://github.com/A3lxq?tab=repositories&q=synnefo-)
series.

This box: a local Anvil (Foundry) devnet running `ConfigVault.sol`.
Its `initialize` function was only ever meant to run once, but has no
guard stopping it from running again -- call it yourself with your own
address and you own the contract. 10 real flags, no decoys.

> "Nobody ever called `initialize` a second time in two years of
> production use, so nobody ever noticed it was still just an ordinary
> public function." — see [`STORY.md`](STORY.md) for the full case
> file.

## Running it

This box is built and provisioned per-team by
[ctf-orchestrator](https://github.com/A3lxq/CTF-orchestrator) (Docker
backend) -- this repo holds the box's own source, which the
orchestrator pulls in as a git submodule under its own
`boxes-src/ledgerfall-master-accesscontrol/`.

To build and run it standalone for testing (from this repo's root):
```bash
docker build -t ctf-boxes/ledgerfall-master-accesscontrol:latest -f docker/Dockerfile .
docker run -d -e CTF_SECRET=<any-string> \
    -p 8545:8545 -p 8547:8547 -p 2222:22 \
    ctf-boxes/ledgerfall-master-accesscontrol:latest
```

Then point any `web3.py`/Foundry client at `http://<host>:8545`, and
`curl http://<host>:8547/` for the banner (contract address, ABI,
source, and a set of pre-funded dev accounts to use as your own
wallet) and `curl http://<host>:8547/flags` for live flag status.

## More

- [`STORY.md`](STORY.md) — the in-universe case file
