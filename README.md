# Li Bai: Learn Chinese Poems

Learn Chinese by following the poet Li Bai through 13 places and 13 poems.

## Support

Questions, feedback or a problem with the app? Email marswei20@gmail.com

## Privacy Policy

Last updated: December 30, 2026

- **No data collection.** The app does not collect, upload or share any personal data. It has no ads, no analytics, no tracking and no account.
- **Voice recordings.** If you allow microphone access, the app can record you reading a line so you can listen back. The recording stays on your device, is never sent anywhere, and is deleted when you move to the next line or leave the activity. The microphone is optional.
- **Progress and settings.** Stars, language and reading settings are stored only on your device. You can reset progress in Settings, and deleting the app removes everything.
- **Children.** Because no personal data is collected from anyone, none is collected from children.
- **Changes.** If this policy changes, the new version will be posted on this page.

Contact: marswei20@gmail.com

© 2026 Minami Studio

---

# 开发说明 · 李白诗旅 (LiBai)

面向海外华人儿童的中文学习 App：沿着李白的一生旅行，每到一处学一首诗。

## 运行

用 Xcode 打开 `LiBai.xcodeproj`，选择 scheme `LiBai`，⌘R。
SwiftUI，零第三方依赖，最低 iOS 16.0（iPhone 8 最高支持到 iOS 16.7）。

## 玩法

人生地图 → 每站：故事 + 全诗朗读 + 3 个活动，各得 1 颗星，满 2 颗星解锁下一站。

- 跟我读：听普通话、录音、回放对比（录音只在本机，用完即删）
- 听音找图：听词语，点图片
- 拼诗句：按顺序点汉字，还原诗句

## 语言

- 界面和释义默认跟随系统语言，用户可在设置页自行切换（`LanguageStore`）：英、简中、繁中、日、法、西；其他语言显示英文。
- 朗读固定为普通话 (zh-CN)。

## 目录

- `LiBai/Resources/journey.json`：全部站点、诗、拼音、词语、翻译。增加站点只改这里。
- `LiBai/Resources/Localizable.xcstrings`：界面文案。
- `LiBai/Views`、`Services`、`Models`：代码。文件夹与 Xcode 同步，新文件自动加入工程。

## 真人录音

默认使用系统语音合成。把 m4a 放进 `LiBai/Resources/` 即自动替换，无需改代码：

- 整首诗：`lushan.m4a`
- 单句：`lushan_1.m4a` … `lushan_4.m4a`（前缀是 journey.json 里的 `id`）

## 插画

词语图：`Assets.xcassets/word_<image>.imageset`，`image` 是 journey.json 里词语的字段，由 `python3 tools/draw_words.py [image ...]` 生成。

站点图：
`Assets.xcassets/stop_<id>.imageset`，由 `python3 tools/draw_stops.py [id ...]` 生成（需要 Pillow）。
换成画师的作品时，直接替换同名 PNG 即可；画面会裁成圆形，重要内容放中间。增加站点时也要加对应的图。
