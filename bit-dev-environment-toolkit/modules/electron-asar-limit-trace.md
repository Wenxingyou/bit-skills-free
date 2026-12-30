
# Electron app.asar 限制溯源

## 适用场景

用户问某桌面客户端（WorkBuddy 等 Electron 应用）里某个限制为什么存在。这类问题的答案不在网上，在打包产物里。

## 核心事实

`app.asar` 是**未压缩**的归档：一个 JSON header + 所有源文件顺序拼接。因此：
- 源码字符串（含中文文案）以 UTF-8 原样保存，可直接字符串搜索
- JS 已被 bundle 成单个巨大文件，行内可能有上万字符，常规 grep 输出会被截断

结论：**不要用 grep 工具读行，用 Node 脚本按字符偏移取上下文。**

## 工作流

### 1. 定位 asar 文件
常见路径：`<安装目录>/resources/app.asar`。
WorkBuddy 本机：`D:/Program Files/wb/WorkBuddy/resources/app.asar`。
另有 `app.asar.unpacked/` 存放无法打包的原生模块（也是明文，可搜）。

### 2. 写取证脚本（放工作区，不要放 /tmp —— Windows 版 node 不认 Git Bash 的 /tmp）

```js
const fs = require('fs');
const s = fs.readFileSync('D:/Program Files/wb/WorkBuddy/resources/app.asar').toString('utf8');
function at(kw, before, after, max) {
  let i = s.indexOf(kw), n = 0;
  console.log('######## ' + kw + ' ########');
  while (i !== -1 && n < (max || 4)) {
    console.log('--- @' + i + ' ---');
    console.log(s.slice(Math.max(0, i - before), i + after).replace(/\s+/g, ' '));
    i = s.indexOf(kw, i + 1); n++;
  }
  if (n === 0) console.log('(not found)');
}
at('关键词', 900, 500, 6);
```

运行：`<NODE_BIN> "<工作区绝对路径>/trace.js"`

### 3. 三级递进搜索（每级用上一级的发现作为下一级的关键词）

1. **文案** → 用用户看到的中文原话（如「预览上限」），命中 i18n 资源。注意中文与英文各一份，取中文那份（离用户视角近）。
2. **模板变量与判定** → 从文案里的 `{limit}` 反查使用点（搜 key 名，如 `fileTooLargeDesc"`），找到调用它的组件与 `reason === "oversize"` 这类分支。
3. **常量定义** → 搜变量名（如 `DEFAULT_PREVIEW_SIZE_LIMIT_BYTES`）找赋值处，通常在同一文件的 `init_xxx` 里。

若第 2 步的关键词命中太多无关项（如 `oversize` 在 axios 里有几十处），改用**偏移区间直读**：把已知命中点前后 20–30K 字符整段打印，用 `| fold -w 3000 | head -20` 分页看。

### 4. 判断是否可调（用户最关心的落点）

搜限制变量同时被哪些地方读取，区分三种情况：
- **硬编码常量**，无外部输入 → 不可调
- **React prop / 函数参数传入**（如 `previewSizeLimit`） → 只有上游宿主或产物元数据能给，用户侧无开关
- **读配置/环境变量/settings 文件** → 可调，给出具体文件与字段

顺带搜同客户端其他阈值常量做横向对比，能回答"为什么是这个数"（通常是统一的工程经验量级）。

### 5. 收尾

删掉工作区里的临时脚本。

## 易踩的坑

- Grep 工具直接搜 `.asar` 会因单行超长而输出不可用，且对整个用户目录搜索会 30s 超时 → 必须用 Node 脚本
- 中文搜索词优先；英文关键词常命中第三方库（axios、follow-redirects 等）造成噪声
- `10 * 1024 * 1024` 这类表达式源码里可能保留，也可能被 minify 成 `10485760`，两种都要搜
- 格式化函数决定用户看到的字面值：`toFixed(1)` 会让 10 MiB 显示成 "10.0 MB"，而 `Math.round` 会显示 "10 MB"。解释"为什么显示 10.0 而不是 10"时要查这个函数

## 已验证案例

WorkBuddy 客户端 PPT/文档预览 10.0 MB 上限：
`packages/context-viewer-components/src/media-preview/utils/preview-size-limit.ts`
`DEFAULT_PREVIEW_SIZE_LIMIT_BYTES = 10 * 1024 * 1024`，受控类型 `{document, spreadsheet, presentation, code, diagram}`，判定 `size >= limit`；无用户侧配置入口。
