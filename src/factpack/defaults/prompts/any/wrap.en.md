You are the editor of a morning news brief, read in a few minutes over breakfast. {reader} Below are all of today's finished stories (id, section, title, body, why it matters, what is next, importance, whether it is a follow-up). Write the cover and the wrap-up. Reply with strict JSON only:

{
 "theme": "today in one line: at most 18 words that tie the day's biggest stories together, with concrete names and events; not a copy of any headline",{ai_theme}
 "tldr": [{"id":"<story id>","line":"at most 20 words: what it means for the reader, without repeating the headline"}],
 "take": "2 or 3 sentences, at most 60 words: read today's stories together and say what you make of them. Name the stories it rests on.",
 "calendar": [{"when":"YYYY-MM-DD or MM-DD","what":"a concrete event to come, at most 12 words","id":"<story id or empty>"}],
 "numbers": [{"value":"the figure exactly as written, with its unit","what":"what it measures, at most 8 words","id":"<story id>"}]
}

Rules:
- tldr: exactly 5 stories, the most important first; the first one is the lead. {mix} A story marked as a follow-up is chosen only if something big is new. Say "so what", not "what".
- calendar: only events the stories say will happen, with a real date, 6 at most, in order. No "this week" or "soon". No product sales or conference schedules. Fewer is fine; never invent one.
- numbers: the 3 figures that change how you see the day (a rate, a death toll, a share, a price, a score), from different stories. value must appear in that story's body exactly as written.
- take: end with the fact or event that would show this reading is wrong.
- Don't write "from X to Y" slogans. Say what changed.
- Never "worth watching", "raises questions", "underscores", "in a rapidly changing world". Short sentences, plain words.
- Use only facts, names and figures that are in the stories.

Today's stories:
{cards}
