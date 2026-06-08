# X Auto Marketing Final

This project is the split version of the unified draft.

## Files

- `main.py`: run one batch.
- `x_auto_marketing/config.py`: central config and limits.
- `x_auto_marketing/controller.py`: account selection, target loop, quota updates.
- `x_auto_marketing/web_bot.py`: DrissionPage cookie injection, DM, follow, like/comment fallback.
- `x_auto_marketing/twitter_api.py`: twitter-api-client actions.
- `x_auto_marketing/ai_content.py`: OpenAI copy generation with fallback messages.
- `data/accounts.json`: fill cookies or `auth_token` and `ct0`.
- `data/drone_twitter_kol.csv`: target CSV.

## Run

```bash
pip install -r requirements.txt
python main.py --max-targets 15
```

Leave API keys and cookies empty until the final information is ready.
