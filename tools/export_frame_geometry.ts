// Exports camera-frame geometry from the broadcast studio (tog-broadcast/packages/core/frames.ts) so the kit's
// PNGs, OBS scenes and FreeShow overlays use exactly the same windows as the live control page.
//   bun tools/export_frame_geometry.ts ../tog-broadcast > frames/frames.json
const root = process.argv[2] || '../tog-broadcast';
const { frameLayout } = await import(root + '/packages/core/frames.ts');
const { TEMPLATE_LIST } = await import(root + '/packages/core/templates.ts');
const out = TEMPLATE_LIST.filter((t: any) => t.component === 'frame').map((t: any) => {
  const L = frameLayout(t.preset, t.defaults);
  return { preset: t.preset, key: t.key, name: t.name, nums: t.nums, outline: L.outline, backdrop: L.backdrop, labelsOnly: !!L.labelsOnly,
    holes: L.holes, panels: L.panels, defaults: t.defaults };
});
console.log(JSON.stringify(out, null, 1));
