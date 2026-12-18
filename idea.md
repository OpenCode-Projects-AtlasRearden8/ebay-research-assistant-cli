Problem: eBay resellers need to know whether an item is selling and at what price before they buy inventory, but paid tools cost too much and manual sold-listing research takes hours. Example: a thrift flipper finds a used Sony WH-1000XM4 headset at a garage sale for $60 and has no quick way to tell if completed eBay listings are averaging $130 or $90 this month, or whether demand is trending up or down.

Who: part-time eBay resellers and thrift flippers who source inventory locally and sell on eBay, typically with under $2,000 in monthly sales.

Today: they cope by keeping spreadsheets of past sales, manually opening eBay sold listings one at a time, and guessing at market timing—which leads to overpaying for inventory or listing items at prices that sit unsold for weeks.

Alternatives: Keepa (Amazon-focused price history, paid subscription, not eBay); Terapeak/eBay Terapeak Research (eBay's own demand tool, requires an eBay store or paid plan and is web-only). Both lack a free, local-first CLI that works offline with Ollama.

Why this wins: a free local-first Python CLI that tracks eBay price trends, analyzes demand through a configurable OpenAI-compatible endpoint (default Ollama, no API key), and emits Markdown/JSON listing-optimization suggestions—built for resellers who can't afford Keepa and don't want to research by hand.

VERDICT: BUILD
