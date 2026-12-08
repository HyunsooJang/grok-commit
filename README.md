# grok-commit

Tiny, zero-dependency CLI that writes git commit messages from your staged diff using the [Grok](https://grok.com) (xAI) API.

Built with Grok for the Grok for Builders program.

## Install

```bash
curl -O https://raw.githubusercontent.com/HyunsooJang/grok-commit/main/grok_commit.py
chmod +x grok_commit.py
```

Requires Python 3.8+ and an xAI API key from <https://console.x.ai>.

## Usage

```bash
export XAI_API_KEY=your_key
git add -p
python3 grok_commit.py            # print a suggested Conventional Commits message
python3 grok_commit.py --commit   # print it and commit with it
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `XAI_API_KEY` | (required) | Your xAI API key |
| `GROK_MODEL` | `grok-4` | Grok model name (or use `--model`) |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | API base URL |

Large diffs are truncated to 30,000 characters before being sent.

## License

MIT
