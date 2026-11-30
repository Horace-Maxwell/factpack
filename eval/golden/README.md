# Golden days · 黄金日标注

每个 `YYYY-MM-DD.json` 列出当天早报"应该收录"的事件，用来算必选召回率（`factpack eval recall`）。

标注是**盲标**：标注者（Claude 子代理）只看公开资料（Techmeme、Wikipedia Current Events、smol AINews、市场收盘综述等），
看不到被测早报当天发了什么。所以这是"银标"：上线前请人工抽查，`reviewed` 改成 true 才算金标。

## 时间窗

早报 D 在 D 日 08:30 ET 生成、09:00 ET 发送。窗口 = D-1 08:30 ET 到 D 08:30 ET（24h）。窗口外的事件不标。
匹配时 D-1、D+1 的早报命中算"边界命中"，单独计数（事件可能在前一天就已报过）。

## 格式

```json
{
  "day": "2026-11-26",
  "window_utc": ["2026-11-25T13:30:00Z", "2026-11-26T13:30:00Z"],
  "labeler": "claude-subagent",
  "reviewed": false,
  "references": ["https://…"],
  "events": [
    {
      "id": "e01",
      "section": "ai",                 // ai | global | finance | tech
      "subsection_hint": "business",   // 仅 ai：llm/open_models/research/agents/tools/infra/business/policy/compute/…
      "tier": "must",                  // must = 读者漏看会不满；should = 好的早报通常会收
      "summary_en": "Anthropic prices its IPO …",
      "summary_zh": "Anthropic IPO 定价 …",
      "time_utc": "2026-11-25T21:00:00Z",
      "match": [["Anthropic"], ["IPO", "上市", "listing"]],
      "evidence": ["https://…", "https://…"]
    }
  ]
}
```

`match` 是"与"组合的关键词组：每组里任一字符串（不区分大小写的子串）出现在卡片文本（`title_zh + title + lede + body`）中，
该组即满足；所有组都满足才算命中。早报里公司、产品、模型名保留英文，人名、国名多为中文，所以每组都要同时给中英文写法。
关键词要足够具体，避免误命中（不要只写 "AI"、"OpenAI" 这种单组宽词）。
