# 采集清单与辅助脚本

脚本只处理已经取得的本地采集内容，无浏览器自动化或网络下载功能。使用当前环境提供的 Python、python-docx 1.2 及 lxml。若存在环境专用文档工具，优先沿用其依赖与渲染工具。

## 执行

在有写权限的任务目录准备 UTF-8 JSON 清单和图像文件，输出采用新的文件名。

```bash
python3 scripts/transcript_docx.py build snapshot.json transcript.docx
python3 scripts/transcript_docx.py check snapshot.json transcript.docx
```

更新时提供最新完整清单和旧文件。

```bash
python3 scripts/transcript_docx.py build snapshot-new.json transcript-new.docx --base transcript.docx
python3 scripts/transcript_docx.py check snapshot-new.json transcript-new.docx --base transcript.docx
```

相对图像路径以清单所在目录为基准。原图文件用于新增块的生成，原文件缺失时不能凭哈希复建图像。已收录旧块的校验可直接检查旧 Word 中的嵌入字节。

首次生成会在 DOCX 的自定义 XML 中保留采集清单与消息范围。该记录只含本次授权导出的内容及其定位信息，用于增量定位和校验。后续软件可能移除该记录，届时按主流程手动定位并验证。

build 命令会在写出文件前完成结构校验。check 命令可重新检测成品是否被改动。脚本不会生成 PDF 或做逐页视觉审阅，这部分使用当前环境的文档渲染工具完成。

source.complete 为 false 时，先继续取得缺失内容。确实需要交付已取得的部分时可加 --allow-partial，并在交付中列明缺口。该参数不改变原始清单中的完成状态。

## 最小清单

```json
{
  "schema_version": 1,
  "source": {
    "title": "对话标题",
    "locator": "已验证的对话地址或来源标识",
    "captured_at": "2026-12-21T10:00:00+08:00",
    "first_id": "m1",
    "last_id": "m2",
    "message_count": 2,
    "complete": true
  },
  "layout": {
    "font_ascii": "Arial",
    "font_cjk": "PingFang SC",
    "font_size_pt": 10.5
  },
  "messages": [
    {
      "id": "m1",
      "role": "user",
      "blocks": [
        {"type": "text", "text": "请举个例子。"}
      ]
    },
    {
      "id": "m2",
      "role": "assistant",
      "blocks": [
        {
          "type": "text",
          "style": "body",
          "text": "原文照录，包括 标点。\n这是显式换行。",
          "runs": [
            {"text": "原文照录", "bold": true},
            {"text": "，包括 标点。\n这是显式换行。", "bold": false}
          ]
        }
      ]
    }
  ]
}
```

示例内容用于说明字段。实际时间、字体、标识、数量和文字均从本次来源取得。

## 正文块

每条消息包含 id、role 和有序 blocks。role 可为 user、assistant 或 other。以页面可见角色为依据，other 的可见身份文字需要单独采集。

每个正文块会生成一个段落、表格或图像段落。脚本不额外添加标题或身份标签。通过样式区分用户正文。

| type | 必需内容 | 可选内容 |
| --- | --- | --- |
| text | text 原文 | style、runs、page_break_before |
| table | rows 二维单元格数组 | header_rows、column_weights |
| image | path、sha256、capture | visible_text、width_pt、capture_ref |
| rule | 无文字字段 | 无 |

text 的 style 可为 body、heading1、heading2、heading3、quote、code、list、caption。列表项的实际显示标记也写入 text，例如“1. ”或“• ”。脚本保留这些字符，避免自动编号重排。

runs 各项文本拼接必须与 text 完全一致。可显式记录 bold、italic、underline 布尔值，以及 href 目标。超链接文字仍在 text 中。粗体引号、可见星号等均按来源文字保留。

表格单元格使用 text 和可选 runs，与正文相同。单元格内显式换行用 LF 表示。脚本支持矩形、无合并的单层表格。嵌套、合并或高度依赖前端样式的表格采用完整区域截图，或使用文档工具补充对应原生结构并单独检查。

```json
{
  "type": "table",
  "header_rows": 1,
  "column_weights": [2, 3],
  "rows": [
    [
      {"text": "关系", "runs": [{"text": "关系", "bold": true}]},
      {"text": "原文说明", "runs": [{"text": "原文说明", "bold": true}]}
    ],
    [
      {"text": "分类"},
      {"text": "是一种。"}
    ]
  ]
}
```

图像条目的 SHA-256 来自已经核对范围的原始文件。保留小写十六进制 64 位值，不填示例占位符。可用 Python hashlib.sha256(Path(path).read_bytes()).hexdigest() 取得。

capture 根据实际来源填写 original-image、component-screenshot、message-screenshot 或 page-screenshot。capture_ref 记录对应消息及组件位置。visible_text 可记录图像内部可见文字，保存为 Word 图片替代文字，不会重复出现在正文中。

width_pt 控制 Word 中的物理宽度，脚本会在页面范围内按比例缩放。源文件不被重新采样。支持 python-docx 可读取的 PNG、JPEG 等格式。SVG 先取得经过页面对照的渲染图片，并在需要时另外保留原始 SVG。

## 比对与限制

脚本按消息和正文块顺序复核，逐段比较文本，逐单元格比较表格，检查超链接和显式强调，并以 SHA-256 比较每幅图片。不会先删除空白或标点再比较。

使用 --base 时，还比较旧正文的 OOXML、原有图片和样式，确认增量没有改动旧区域。旧消息内容、顺序或分支变化时，脚本拒绝按纯追加处理。继续按主流程定位差异并修订，或取得用户所需范围后重新生成。

脚本只支持其定义的数据结构。工具未支持的对象、第三方编辑过的文件及缺少采集记录的旧文档，仍可通过当前文档工具完成，并沿用同样的原文、图片和成品复核要求。

清单自身来自错误或不完整采集时，结构校验无法识别所有问题。使用原页面对照、首末边界检查和逐页视觉审阅补足。

