

## 2026-11-24 手机效果层恢复

- 用户反馈：v-mobile 修完布局后效果层过度降级，电脑版有的视觉质量"只剩空白"。模块（todayPanel/homeStats）没空白，空白指效果层被我全砍了。
- v-mobile 中之前强制 `display:none !important` 的藤蔓、`opacity:.6` 的水彩层、因 `pointer: fine` 检测跳过的聚光/倾斜，现在都改为**淡量恢复**。
- 修改文件：`D:\Trae\英语网站\css\style.css`、`D:\Trae\英语网站\js\fx.js`。
- CSS（仍在 `@media (max-width: 768px)` 内，电脑端零影响）：
  - 藤蔓：`display: block !important; opacity: .18; width: 28px !important;` 主茎 stroke-width 1.2，叶片/花苞/卷须 opacity .12，极淡不挡内容。安静模式 `html.fx-quiet .vine-host` 特异性 0-2-0 仍能盖过 v-mobile 的 0-1-0，所以安静页仍完全隐藏。
  - 水彩层：去掉之前 `#wcLayer { opacity: .6 }`，恢复 opacity:1。
  - 新拟态阴影：从 4px 升到 5px，hover/active 不做内阴影降阶（保持抬升感，手机按下反馈够用）。
- JS：`initInteractiveCards` 不再因非 fine 指针直接 return。改为：
  - fine 指针：保持 pointermove 跟随鼠标（电脑端原逻辑不变）
  - coarse 指针：新增 pointerdown → 单次聚光 + 轻倾，pointerup/leave/cancel → 复位。不跟随手指（精度不够且浪费）
  - 两者分支完全独立，电脑端代码路径零变化
- 静态校验：CSS 花括号 617/617（+1）；fx.js `node --check` 返回 0。
- 验收标准：手机浏览器打开 index.html → 页面两侧有**极淡**的藤蔓脉络（不挡字）→ 点击卡片有**轻微抬起和内发光**反馈 → 水彩绽放层恢复（但手机 pointermove 频率低不会密集）→ 进入背单词/真题/听力/模考页时藤蔓仍消失（安静模式）。电脑端视觉/交互必须与之前完全一致。

## 2026-11-24 手机"空白"真正原因与单文件方案

- 用户反馈：手机端背景/设计全无，像"一堆数据堆砌"。截图证据：导航按钮仍是浏览器默认灰色立体边框（CSS 已设 border:none）、页头无苔绿渐变、卡片无白底圆角、todayPanel 与 homeStats 之间一大片空白。
- 结论：手机上只打开了 index.html，css/style.css 与 js/ 共 10 个脚本没有一起传到手机，样式与脚本全部缺失，不是媒体查询写错。
- 校验：css/style.css 无 BOM；项目无外部音频/图片依赖（听力走浏览器语音合成），全部可内联。
- 新增文件：D:\Trae\英语网站\tools\build-single.py（重新生成用，python tools/build-single.py）。
- 新增产物：D:\Trae\英语网站\英语网站-手机版.html，2.46MB，内联 1 个 <style> + 10 个 <script>，外部 http 引用 0，残留 css/js 相对引用 0。
- 桌面端 D:\Trae\英语网站\index.html 未改动，仍为多文件结构，质量不变。
- 浏览器实测（http://127.0.0.1:8101）：单文件版 styleSheets 生效、header 渐变存在、nav-btn border 0px、homeStats 3 项、todayPanel 已渲染、控制台无报错；多文件 index.html 同样 16 张卡片、渐变与统计正常。
- 未验证：当前浏览器工具不支持设置视口尺寸，768/520/400px 媒体查询无法在自动化里模拟，手机实际排版仍需用户真机确认。
- 潜在风险：部分手机浏览器在 file:// 下会限制 localStorage，导致学习数据不保存；如出现该情况，改用 GitHub Pages 或本地服务器访问。

## 2026-11-24 手机端水彩效果轻量化

- 用户要求：手机版点击水彩太卡，要"很小很小、简化很多"，仍卡可删除。
- 修改文件：D:\Trae\英语网站\js\preraph-fx.js（仅 WaterBloom 部分），随后重新生成 D:\Trae\英语网站\英语网站-手机版.html。
- 新增 isMobileFx()：pointer:coarse 或 window.innerWidth <= 768。
- 轻量参数（lite = true 时）：画布 dpr 从最多 2 降到 1；半径 58~104 降到 18~28；层数 3 层降为 1 层；轮廓点数 26 降为 12；飞溅 drops 为 0，颗粒 grains 为 0；寿命 1450ms 降为 620ms；同屏上限 14 降为 3；不描边；160ms 节流。
- 电脑端参数完全未改（仍 3 层、58~104 半径、飞溅与颗粒齐全）。
- 校验：node --check js/preraph-fx.js 通过；浏览器实测电脑版 16 张卡片、渐变正常、WaterBloom 存在、控制台无报错。
- 未验证：无法模拟手机视口，lite 分支需真机确认；若仍卡，下一步直接把 auto() 在手机端 return（等于关闭该效果）。
- 开源答复结论：手机版与电脑版是同一套源码的两种打包，只需一个仓库、一份 LICENSE；建议源码入库，单文件产物放 Release 或用 GitHub Pages 直接托管 index.html。

## 2026-11-26 英美音切换 + 朗读延迟优化 + 词根单词详情

- 用户要求：1) 朗读单词可切英美发音；2) 点击到出声要立刻，不能有延迟；3) 词根词缀里的具体单词可点击看释义，若有原型则显示去掉词根词缀后的原型。
- 修改文件：D:\Trae\英语网站\js\app.js、D:\Trae\英语网站\index.html、D:\Trae\英语网站\js\roots.js、D:\Trae\英语网站\css\style.css；已重新生成 D:\Trae\英语网站\英语网站-手机版.html（2.47MB）。
- 发音（app.js）：新增 speechAccent（en-US/en-GB，存 localStorage 键 speechAccent）、speechVoiceCache、refreshSpeechVoices()、pickSpeechVoice()、loadSpeechAccentPref()、syncAccentButtons()、setSpeechAccent()。speakEnglish 改为：仅在 synth.speaking 或 synth.pending 时才 cancel（原来无条件 cancel 会导致 Chrome 延迟甚至吞首字），并显式指定 voice。DOMContentLoaded 里预取语音列表并监听 voiceschanged。
- UI（index.html）：朗读单词按钮旁新增 .accent-switch，两个按钮 美音/英音，data-accent=en-US/en-GB，onclick=setSpeechAccent。
- 词根详情（roots.js）：新增 ROOT_BASE（约 70 条确认过的原型映射）、buildRootWordIndex()（合并 6 个词库建小写索引，含 cn/phonetic）、findRootEntry()、matchAffixVariant()（多变形取最长匹配）、openRootWordDetail()、closeRootWordDetail()。详情弹层显示：单词、音标、释义、所属成分、拆解、原型或"剩余部分不是独立单词"的说明、朗读按钮。
- 数据诚实性决策：不为拿不准的词编造词源。exclude/translate/exit/predict/supervise/connect/combine 等词根为黏着语素，ROOT_BASE 中刻意留空，弹层显示"剩下的部分不是能单独使用的单词"。
- 样式（style.css 末尾 v6 区块）：.accent-switch/.accent-btn、.root-word 可点击态与 hover、.rwd-* 弹层（含 768px 适配）。
- 校验：node --check 通过 app.js 与 roots.js；CSS 花括号 654/654；用 Node vm 加载 roots.js 实测：unhappy→un+happy(base happy)、ability→-ity(base able)、transform→trans+form(base form)、exclude/translate/exit base=none、connect 最长匹配 con、visible 匹配 -ible；HTTP 200：index.html/js/app.js/js/roots.js/css/style.css。
- 失败与死路：浏览器自动化本轮连续失败（先 Browser guest is not ready，后 navigate 60s timeout），因此没有任何真实点击/视觉证据；不能声称弹层外观与语音效果已验证。
- 待用户真机验证：点美音/英音是否有对应口音、点击后出声是否明显变快（取决于系统是否装了英式语音；Windows 默认可能只有 en-US，此时切英音会回退到美音）。

## 2026-11-26 进一步压缩朗读延迟（语音预热）

- 用户反馈：上一版改完点朗读仍有等待。判定主因是浏览器 TTS 引擎冷启动（首次加载系统语音）+ 可能选中网络语音。
- 修改文件：D:\Trae\英语网站\js\app.js、D:\Trae\英语网站\index.html（朗读按钮加 id="speakBtn"）；已重新生成 英语网站-手机版.html（2.48MB）。
- 新增 warmUpSpeech()：用户任意 pointerdown（document capture）或鼠标移入朗读按钮时，用 volume=0、rate=3 的空串静默唤醒引擎；8 秒节流；正在朗读时不插队。speechWarmUntil 用于标记预热窗口。
- speakEnglish()：若在预热窗口内（900ms）且引擎正在播静音串，不 cancel 直接排队，避免引擎重启延迟；窗口外才 cancel。
- pickSpeechVoice() 顺序改为：目标口音本机语音 → 目标口音任意语音 → 另一口音本机语音 → 任意英文。即尊重所选口音，同口音内优先 localService=true 的本机语音。
- setSpeechAccent('en-GB') 若系统无 en-GB 语音，toast 提示"系统里没有装英式语音"。
- 验证方式：用 Node vm 抽取 app.js 朗读代码块，桩造 speechSynthesis 实测：默认 en-US 选中 Local US；预热发出 volume=0 空串；预热窗口内朗读 cancel 次数 0；超窗口 cancel 1 次；切 en-GB 后选中 en-GB 语音。node --check 通过；HTTP 200。
- 未验证：真实浏览器听感（浏览器自动化本轮不可用）。预热对用户可感知的提速幅度需真机确认。
- 客观限制：若系统只装了网络语音（如 Chrome 的 Google 语音），每次合成都需联网，预热无法消除全部延迟；需要用户在系统里安装本地英文语音或改用 Edge。

## 2026-11-26 背单词位置记忆 + 语音保活

- 用户反馈：1) 换词库/切板块/关站后，背到第几个词不记录，再进来从头开始；2) 朗读仍有可感知延迟。
- 修改文件：D:\Trae\英语网站\js\app.js；已重新生成 英语网站-手机版.html（2.48MB）。
- 位置记忆：新增 wordPosKey/wordBankKey/wordViewKey、saveWordPosition()、readWordPosition()、restoreWordBankSelection()。存储键形如 cet_wordpos_<userId或guest>_<bank>、cet_wordbank_<userId|guest>、cet_wordview_<userId|guest>。showWord() 末尾保存位置；loadWordBank() 进入时按词库恢复位置（越界则从 0）；showPage('words') 先 restoreWordBankSelection() 再 loadWordBank()，同时恢复词库下拉与显示模式。
- 语音保活：新增 speechKeepTimer、startSpeechKeepAlive()（进入背单词页预热并每 9 秒静默预热一次）、stopSpeechKeepAlive()（离开背单词页或 pagehide 时清除）。解决 Chrome/Edge 闲置约 15 秒后引擎休眠导致再次朗读变慢。
- 新增提示：若检测到选中的语音 localService === false（网络语音），首次朗读提示一次"每次都要联网合成所以偏慢，换 Edge 或装本地英文语音"。
- 验证：node --check app.js 通过；Node vm 桩测位置记忆：u1 保存 cet6 位置 42→读取 42，切 u2→0，恢复词库选中 cet6、显示模式 both，cet4full 独立为 0；桩测语音：预热发出 volume=0 空串、重复 startSpeechKeepAlive 只创建 1 个定时器、真实朗读 ability 生效、cancel 0 次。
- 未验证：真实浏览器听感与真实换词库/关站行为，浏览器自动化本轮不可用。
- 重要限制：localStorage 按浏览器 + 页面来源隔离，电脑版与手机单文件版属于不同来源，进度不互通；换浏览器/清缓存会丢失。

## 2026-11-27 手机浏览器无语音合成 → 在线发音兜底

- 用户反馈手机版点朗读弹出"当前浏览器不支持语音朗读"，询问是否只能靠浏览器。截图证据：toast 文案正是旧代码里 `!('speechSynthesis' in window)` 分支，说明该手机浏览器内核没有 Web Speech API（国产浏览器常见）。
- 修改文件：D:\Trae\英语网站\js\app.js；已重新生成 英语网站-手机版.html（2.48MB）。
- 新增 SPEECH_API_OK 判定；新增 isTouchDevice()、wordAudioUrl()、preloadWordAudio()、speakOnline()。
- 兜底方案：有道词典发音接口 https://dict.youdao.com/dictvoice?audio=<词>&type=2(美)/1(英)，用 Audio 元素播放，不依赖 Web Speech API。
- speakEnglish()：无 API 直接走 speakOnline；有 API 时若 onerror 或手机端 1.5 秒未 onstart，自动切到 speakOnline。
- 移动端不再做静默预热与 9 秒保活（iOS 等对非手势 speak 有限制，可能有反效果）。
- showWord() 末尾调用 preloadWordAudio(word.en)，切口音后也重新预载，点击时直接播放。
- 校验：Node vm 桩测两条路径——有 API 时走语音合成并按说话人；无 API 时正确生成 type=2/type=1 音频 URL 并播放、首次给一次提示。node --check 通过。有道接口 HEAD 实测 200、content-type audio/mpeg、17240 字节。
- 未验证：真机浏览器播放效果（浏览器自动化不可用）。
- 已知限制：兜底需要联网；依赖第三方非官方接口，可能变动或被网络拦截；离线且无机内语音时无法朗读。听力练习页仍用同一套语音，若手机无 API 也会受影响，尚未单独扩展。
- 开源提示：引入第三方发音接口后，README 应说明该依赖及其非官方性质。

## 2026-11-27 词根原型释义补全 + 已学标记 + 复习/小测流程

- 用户要求：1) 词根详情里缺少含义的原型补上；2) 每张词根卡片右上角加"已学"；3) 按背单词思路把词根小测升级为复习+做题流程。
- 修改文件：D:\Trae\英语网站\js\roots.js、D:\Trae\英语网站\css\style.css（末尾 v7 区块）；已重新生成 英语网站-手机版.html（2.49MB）。
- 原型释义：新增 BASE_CN（60 条，覆盖 ROOT_BASE 全部不同原型），弹层取值顺序改为 词库索引 → BASE_CN。原因：四六级词库不含 war/happy 这类基础词，之前查不到就空白。
- 已学状态：新增 rootStateKey/loadRootLearned/saveRootLearned/rootItemKey/isRootLearned/markRootLearned/toggleRootLearned/countRootTotal/countRootLearned，存储键 cet_rootlearned_<userId|guest>，值为 {"前缀|un-":1} 形式。
- 卡片界面：右上角 .root-learned 胶囊按钮，未学时"标记已学"，已学时"✓ 已学"并高亮；卡片加 .learned 边框。上方新增 .root-learn-bar 显示 已学 X / 总数 与进度条，以及"📖 复习""🎯 小测"两个入口。按钮从原 root-tabs 内移出。
- 流程：rootQuiz 增加 mode（review/quiz）与 wrong 列表。复习=翻卡（先想→显示答案→记住了/还没记牢，记住了即标记已学）；小测=4 选 1，答对自动标记已学，答错进 wrong；结束页显示得分、错题清单、复习错题/再测/返回。修复了原版答题后选项重排的问题（opts 存在 rootQuiz.opts，optsFor 校验）。
- 小测范围：已学 ≥4 时只考已学，否则考全部。
- 校验：node --check roots.js 通过；CSS 花括号 688/688；Node vm 实测：60 个原型全部有释义、卡片含已学按钮与统计条、toggle 计数正确、复习翻面与"记住了"写入、答题前后选项顺序一致、答对自动标记已学、结束页标题正确。
- 未验证：真实浏览器视觉（自动化不可用），需用户确认徽标位置是否与长词形（如 in- / im- / il- / ir-）重叠。

## 2026-11-28 翻卡/词根复习增加多种小测 + 词库 a-z 列表

- 需求：1) 翻卡背单词与词根词缀的复习环节统一为一个复习入口，内含"再看一遍 / 汉语选择 / 英文选择 / 填空拼写"；2) 在词库选择旁加"词库列表"按钮，按首字母 a-z 展示当前词库全部单词并可点击跳转。
- 修改：index.html（#wordViewMode 后加 📋 词库列表、🎯 复习 两个按钮）；js/app.js 末尾新增复习小测与词库列表模块；js/roots.js 改造复习入口与三种题型；css/style.css 末尾 v8 区块（.ovl/.ovl-panel/.rev-grid/.wq-*/.letter-bar/.bank-list）。
- app.js 新增：ensureOverlay/closeOverlay/shuffleArr/currentBankText/openWordReview/renderWordReviewHome/wordQuizTitle/startWordReview/quitWordReview/buildWordOptions/renderWordReview/flipWordCard/cardReview/answerWordQuiz/checkWordSpell/nextWordQuiz/renderWordReviewDone/openWordBankList/setBankLetter/renderBankList/jumpToWordAt。复习范围=已背过部分(前 currentWordIndex 个)随机最多10题，不足则取前20。选项按索引传递 onclick，避免引号转义问题。
- roots.js 新增：openRootReview/renderRootHome/rootQuizTitle/rootSpellAnswer/buildRootOptions；startRootQuiz(mode) 支持 cn/en/spell；answerRoot 改为索引传参；新增 checkRootSpell；答题页与结束页按模式显示标题；结束页加"换个方式"。
- 词库列表：按首字母分组并组内排序，字母切换只渲染当前字母，避免 4000+ 节点卡顿；点击单词直接跳转并保存位置。
- 校验：node --check 两个 js 通过；CSS 花括号 726/726；Node vm 实测：汉语选择 10 题/4 选项、答对计分、选项刷新后不重排、拼写判定正确、词库列表 26 组且组内有序、跳转生效、词根首页四种方式齐全、英文选择答对并自动标记已学、拼写答案规范化(anti-→anti)。
- 未验证：真实浏览器视觉与手机触控体验（自动化不可用）。

## 2026-11-29 词库列表改为全量连续滚动

- 用户反馈：之前列表一次只显示一个首字母下的词，要求展示整个词库、可上下滚动。
- 修改：js/app.js 的 renderBankList 改为一次性渲染所有字母区块（id=bankSec-A..Z，标题含词数），setBankLetter 改为滚动定位到对应区块并只切换高亮（不再重渲染）；openWordBankList 打开时自动滚到当前单词所在首字母。css v8 的 .bank-list 改为单列纵向列表，新增 .bank-sec-title、.bank-body，.bank-item 改为左右排列（左单词右释义）。
- 性能实测（Node）：四级 4544 词汇，生成 HTML 6ms、455KB、4544 条全部渲染，可接受；浏览器解析预计百毫秒级。
- 未验证：真机滚动流畅度（自动化不可用）。

## 2026-11-29 翻卡复习改为页内展示（与词根复习一致）

- 用户反馈：翻卡背单词的复习是弹窗，要求改成和词根词缀一样的页内形式。
- 修改：index.html 给导航行/进度行加 id（wordNavRow、wordProgressWrap），新增 #wordReviewBox（在 #wordModeFlash 内、进度行之后）；js/app.js 新增 showWordReviewUI(on)，openWordReview/quitWordReview/renderWordReviewHome/renderWordReview/renderWordReviewDone 全部改为渲染到 #wordReviewBox，容器从 .ovl-panel 改为 .q-paper，头部改为"标题 + 退出/返回单词"；loadWordBank、jumpToWordAt、switchWordMode 中退出复习并隐藏；css 末尾加 #wordReviewBox 间距。
- 残留检查：app.js 中已无 wordReviewOvl 引用；两个 js 通过 node --check。
- Node vm 实测：打开复习后复习框 display=block、单词卡与导航行=none；首页四种方式齐全且不含 ovl-panel；开始答题可进入；退出后复习框 none、单词卡恢复。
- 未验证：真机视觉。
