import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { expect, test } from '@playwright/test';
import { generatePlatformFiles, loadAllPlatformConfigs, planPlatformInstallActions, renderSkillFile } from '../../src/utils/template.js';

const DESCRIPTION =
  'UI/UX design intelligence for web, mobile, and desktop. This skill should be used when designing, building, reviewing, or fixing interfaces, including pages, components, design systems, accessibility, interaction, responsive layout, typography, color, charts, and stack-specific UI implementation. Searchable local data: 80 searchable styles (51 active), 194 product palettes and reasoning profiles, 74 font pairings, 141 UX guidelines, 105 icons, 20 GSAP presets, 25 chart types, and 23 stacks.';

test('all platform metadata uses one accurate activation description', async () => {
  const configs = await loadAllPlatformConfigs();
  expect(configs.size).toBe(26);
  for (const [platform, config] of configs) {
    expect(config.description, platform).toBe(DESCRIPTION);
    if (config.frontmatter?.description) {
      expect(config.frontmatter.description, platform).toBe(DESCRIPTION);
    }
  }
});

test('rendered guides expose the deterministic query contract', async () => {
  const configs = await loadAllPlatformConfigs();
  for (const [platform, config] of configs) {
    const content = await renderSkillFile(config);
    expect(content, platform).toContain('## Query Contract');
    expect(content, platform).toContain('one dominant intent');
    expect(content, platform).toContain('2–5 meaningful terms');
    expect(content, platform).toContain('Retry once');
    expect(content, platform).toContain('Do not persist unverified output');
    expect(content, platform).toContain('explicit accessibility outcome terms');
    expect(content, platform).toContain('semantic UX outcome first, then the detected stack');
    expect(content, platform).toContain('orphan heading line balance' + '" --domain ux');
    expect(content, platform).toContain('badge chip label wraps' + '" --domain ux');
    expect(content, platform).toContain('live badge count screen reader' + '" --domain ux');
    expect(content, platform).toContain('rapid chip animation interrupted' + '" --domain ux');
    expect(content, platform).toContain('chip badge overflow nowrap' + '" --stack html-tailwind');
    expect(content, platform).toContain('React/Next.js performance');
    expect(content, platform).toContain('Native/app interface guidance');
    expect(content, platform).not.toContain('React Native perf | `react`');
    expect(content, platform).not.toContain('Searches domains in parallel');
    expect(content, platform).not.toContain('Always start with `--design-system`');
  }
});

test('rendered examples encode mode, retry, and persistence boundaries', async () => {
  const config = await loadAllPlatformConfigs().then(configs => configs.get('codex'));
  expect(config).toBeDefined();
  const content = await renderSkillFile(config!);
  expect(content).toContain('keyboard focus modal' + '" --domain ux');
  expect(content).toContain('rerender memo list' + '" --domain react');
  expect(content).toContain('virtualized list' + '" --stack react-native');
  expect(content).toContain('--output-dir "<project-root>"');
  expect(content).toContain('Read an existing `MASTER.md` before deciding whether `--force` is justified');
});

test('guides route to on-demand rules without inlining the catalog', async () => {
  for (const [platform, config] of await loadAllPlatformConfigs()) {
    for (const global of [false, true]) {
      const content = await renderSkillFile(config, global);
      expect(content, platform).not.toMatch(/\{\{(?:[#/](?:NO)?QR|REFERENCE_PATH)\}\}/);
      expect(content, platform).not.toContain('`ime-composition-enter`');
      expect(content, platform).toContain('references/quick-reference.md');
      expect(content, platform).toContain('references/pro-rules.md');
      expect(content, platform).toContain('replay source agreement');
      expect(content.trim().split(/\s+/).length, platform).toBeLessThan(3800);
      if (config.sections.quickReference) {
        expect(content, platform).toContain('## Quick Reference');
        expect(content, platform).toContain('Quick Reference §6:');
      } else {
        expect(content, platform).not.toContain('Quick Reference §');
        expect(content, platform).toContain('`"color-dark-mode color-accessible-pairs" --domain ux`');
      }
    }
  }
});

test('all detailed rules and native checks ship with matching plugin copies', async () => {
  for (const file of ['quick-reference.md', 'pro-rules.md']) {
    const bundled = await readFile(new URL('../../assets/templates/base/' + file, import.meta.url), 'utf8');
    const plugin = await readFile(new URL('../../../.claude/skills/ui-ux-pro-max/references/' + file, import.meta.url), 'utf8');
    expect(bundled.replace(/\r\n/g, '\n')).toBe(plugin.replace(/\r\n/g, '\n'));
    if (file === 'quick-reference.md') {
      expect(bundled).toContain('`ime-composition-enter`');
      expect(new Set([...bundled.matchAll(/^- `([^`]+)`/gm)].map(match => match[1])).size).toBeGreaterThanOrEqual(241);
    }
  }
});

test('preview and install recover partial reference copies without replacing custom rules', async ({}, info) => {
  const root = info.outputPath('partial');
  const dir = info.outputPath('partial', '.agents', 'skills', 'ui-ux-pro-max', 'references');
  await mkdir(dir, { recursive: true });
  const custom = dir + '/quick-reference.md';
  await writeFile(custom, 'custom rule');
  const preview = await planPlatformInstallActions(root, 'codex');
  expect(preview.some(s => s.includes('preserve review reference') && s.endsWith('quick-reference.md'))).toBe(true);
  expect(preview.some(s => s.includes('write review reference') && s.endsWith('pro-rules.md'))).toBe(true);
  await generatePlatformFiles(root, 'codex');
  expect(await readFile(custom, 'utf8')).toBe('custom rule');
  expect(await readFile(dir + '/pro-rules.md', 'utf8')).toContain('Pre-Delivery');
  expect(await generatePlatformFiles(root, 'codex')).toEqual([]);
});
