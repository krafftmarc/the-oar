import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import MarkdownIt from 'markdown-it';
import footnote from 'markdown-it-footnote';

// Full-content feed of The Oar's hand-written analysis posts (the `posts`
// collection only -- not the daily digests or per-story pages). Footnotes are
// rendered to real footnote HTML so they survive a Substack RSS import instead
// of leaking through as literal "[^1]" markers.
const md = new MarkdownIt({ html: true, linkify: true }).use(footnote);

export async function GET(context) {
  const posts = (await getCollection('posts', (p) => p.data.draft !== true))
    .sort((a, b) => (a.data.date < b.data.date ? 1 : -1));

  return rss({
    title: 'The Oar — Analysis',
    description:
      'Independent, hand-written analysis of California water, and how we see it.',
    site: context.site,
    items: posts.map((p) => ({
      title: p.data.title,
      pubDate: new Date(p.data.date),
      link: `/post/${p.id}`,
      content: md.render(p.body ?? ''),
    })),
    customData: '<language>en-us</language>',
  });
}
