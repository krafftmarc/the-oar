import { defineConfig } from 'astro/config';

// Rewrite the digests' local "[Full text ->](../stories/<id>.md)" links to the
// site's real /story/<id> routes (mdast 'link' nodes; no extra deps).
function rewriteStoryLinks() {
  return (tree) => {
    const walk = (n) => {
      if (n.type === 'link' && typeof n.url === 'string') {
        // Astro lowercases content-collection IDs, so match that here.
        const m = n.url.match(/^\.\.\/stories\/(.+)\.md$/);
        if (m) n.url = '/story/' + m[1].toLowerCase();
      }
      (n.children || []).forEach(walk);
    };
    walk(tree);
  };
}

export default defineConfig({
  site: 'https://water-digest.example.com',
  markdown: { remarkPlugins: [rewriteStoryLinks] },
});
