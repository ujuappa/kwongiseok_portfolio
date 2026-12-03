// Shared content queries. Every layer (plain pages and scenes) should read
// collections through these helpers so sorting and rules stay in one place.
import { getCollection, getEntry, type CollectionEntry } from 'astro:content';

type MarkdownCollection = 'projects' | 'experience' | 'books' | 'hobbies' | 'tastes' | 'notes';

export const MAX_FEATURED = 3;

/** Published entries of a collection, newest first. */
export async function getPublished<C extends MarkdownCollection>(
  name: C,
): Promise<CollectionEntry<C>[]> {
  const entries = (await getCollection(name, ({ data }) => !data.draft)) as CollectionEntry<C>[];
  return entries.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

/** The highlighted projects (the ones on the resume). Throws, failing the build, if more than three are featured. */
export async function getFeaturedProjects() {
  const featured = (await getPublished('projects')).filter((p) => p.data.featured);
  if (featured.length > MAX_FEATURED) {
    throw new Error(
      `${featured.length} projects are featured; at most ${MAX_FEATURED} can be. ` +
        `Unset \`featured\` on: ${featured.slice(MAX_FEATURED).map((p) => p.id).join(', ')}`,
    );
  }
  return featured;
}

/**
 * Place-tags: put an entry in a village place rather than describe it
 * (docs/town-resume/plan.md → How an entry finds its place).
 */
export const PLACE_TAGS = [
  'newsroom', // AI news and markets
  'cinema', // haptic cinema
  'clocktower', // town hall clock tower
  'market', // market information booth
  'office', // solutions office
  'school', // schoolhouse: education and teaching
  'station', // train station: service
] as const;
export type Place = (typeof PLACE_TAGS)[number];

/**
 * Tags that place an entry in a village building rather than describe it.
 * Scenes read them; visitors never see them in a tag list.
 */
export const INTERNAL_TAGS = new Set<string>(PLACE_TAGS);

/** The village place an entry's tags put it in, if any. */
export const placeOf = (tags: string[]): Place | undefined =>
  PLACE_TAGS.find((p) => tags.includes(p));

/** The tags to show visitors. */
export const publicTags = (tags: string[]) => tags.filter((t) => !INTERNAL_TAGS.has(t));

export async function getProfile() {
  const profile = await getEntry('profile', 'main');
  if (!profile) throw new Error('src/content/profile.yaml needs an entry with `id: main`.');
  return profile.data;
}

const monthYear = new Intl.DateTimeFormat('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' });

export const formatMonth = (d: Date) => monthYear.format(d);

/** "Jun 2024 – Dec 2025", "Jun 2024 – present", or "Expected Dec 2026". */
export function formatPeriod(data: CollectionEntry<'experience'>['data']) {
  if (data.expected) return `Expected ${formatMonth(data.date)}`;
  if (data.kind === 'education' && !data.end) return formatMonth(data.date);
  return `${formatMonth(data.date)} – ${data.end ? formatMonth(data.end) : 'present'}`;
}

/**
 * The id of an entry's article on the plain index (/map/). Prefixed by collection
 * so a project and an experience entry, or an entry and a section, never share one.
 */
export const entryAnchor = (collection: 'projects' | 'experience', id: string) =>
  `${collection === 'projects' ? 'p' : 'x'}-${id}`;

/** Prefix a site path with the configured base (the site is served from a subpath on GitHub Pages). */
export function url(path: string) {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
}
