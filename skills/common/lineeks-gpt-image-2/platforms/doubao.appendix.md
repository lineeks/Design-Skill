## Platform adaptation: Doubao (Doubao Work)

- Install location: `%USERPROFILE%\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills\lineeks-gpt-image-2`. Restart the session after installing so the skill metadata is reloaded.
- Delivery is fixed: always show generated images in a rich media card, never with `present_files`:

```
<RichMediaCard>{"refs":["<absolute path>"]}</RichMediaCard>
```

- Reply in Chinese, and include the size, ratio, and saved location. Never paste the API key into a reply.
- Run commands in PowerShell with the system Python (`python`), and quote every path.
- Put several images in one card; split into more cards when there are more than six.
