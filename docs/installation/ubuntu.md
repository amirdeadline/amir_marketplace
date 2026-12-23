# Ubuntu and WSL

## Requirements

```bash
sudo apt-get install -y python3 git      # usually already present
python3 --version                        # 3.10 or later
```

Use `python3` wherever these guides say `python`.

## Use

```bash
git clone -b v2 https://github.com/amirdeadline/amir_marketplace.git
cd amir_marketplace
python3 tools/amp doctor
alias amp="python3 $PWD/tools/amp"       # current shell only
```

## What was tested on Linux

The test suite and `amp validate` run on `ubuntu-latest` in the repository's GitHub Actions workflow for every push to `v2`. See the workflow results for the current status; [../compatibility/README.md](../compatibility/README.md) records what was observed for 2.0.0.

## WSL

Keep the checkout and the project on the same side (both in the Linux file system, or both on the Windows side). Crossing `/mnt/c` works but is slow, and a client running on Windows will not see files rendered only inside the Linux file system.
