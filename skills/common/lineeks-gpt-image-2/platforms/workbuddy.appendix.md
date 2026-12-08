## Platform adaptation: WorkBuddy

- Install location: `%USERPROFILE%\.workbuddy\skills\lineeks-gpt-image-2` (`~/.workbuddy/skills/lineeks-gpt-image-2` on POSIX).
- This package carries the frontmatter WorkBuddy expects: `version`, `origin`, `display_name`, `display_name_en`, `description_zh`, `description_en`, and `visibility`.
- Delivery: present the generated image as an attachment or image block, with its file name, size, and absolute path. Reply in Chinese; English belongs in metadata such as `description_en`, not in a duplicated body.
- WorkBuddy generates `_icon.jpg` and `_skillhub_meta.json` on its side; this repository does not ship them.
