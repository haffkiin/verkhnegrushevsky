/* Interactive real-geometry OpenStreetMap vector map renderer */
window.VGMap = (() => {
  const EXTRA_ADDRESS_LANDMARKS = [
    {
      id: 'lm-school',
      kind: 'school',
      label: 'МБОУ СОШ № 33 им. Н. П. Ксагорариса',
      addr: 'ул. Школьная, 1 (GPS 47.59327, 40.15513)',
      note: 'Точные координаты из OSM и сайта школы.',
      lat: 47.59327,
      lon: 40.15513,
      verified_osm: true,
    },
    {
      id: 'lm-rail',
      kind: 'rail',
      label: 'О.п. Совхоз-10 (бывш. 1148 км)',
      addr: 'СКЖД, код ЕСР 513128',
      note: 'Переименован в октябре 2017 г. Направление Ростов, Каменоломни.',
      verified_osm: true,
      matchKind: 'rail',
    },
    {
      id: 'lm-dima',
      kind: 'shop',
      label: 'Бывший магазин «Дима» (закрыт)',
      addr: 'пер. Октябрьский, 6А (старая метка OSM)',
      note: 'По данным Яндекс Карт магазин закрыт; по этому адресу сейчас работает ПВЗ Ozon.',
      verified_osm: true,
      matchLabel: 'Дима',
    },
    {
      id: 'lm-ozon',
      kind: 'shop',
      label: 'ПВЗ Ozon',
      addr: 'пер. Октябрьский, 6А, ежедневно 09:00 до 21:00',
      note: 'Действующий пункт выдачи (рядом в пер. Октябрьском, 8 работает ПВЗ Wildberries).',
      verified_osm: true,
      matchLabel: 'Ozon',
    },
    {
      id: 'lm-bus',
      kind: 'bus',
      label: 'Автобусная остановка (маршрут № 412)',
      addr: 'район Октябрьского пер. (метка OSM)',
      note: 'Рейс № 412: Верхнегрушевский, Шахты (Центральный рынок).',
      verified_osm: true,
      matchKind: 'bus',
    },
    {
      id: 'lm-center',
      kind: 'center',
      label: 'Центр п. Верхнегрушевский',
      addr: '47.5961° с. ш., 40.1547° в. д.',
      note: 'Основан в 1936 г. как усадьба совхоза № 10.',
      verified_osm: true,
      matchKind: 'center',
    },
  ];

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}) => {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    return node;
  };
  const ptsStr = (pts) => pts.map((p) => `${p[0]},${p[1]}`).join(' ');

  function project(lat, lon, bbox, size) {
    const x = ((lon - bbox.lonMin) / (bbox.lonMax - bbox.lonMin)) * size.w;
    const y = ((bbox.latMax - lat) / (bbox.latMax - bbox.latMin)) * size.h;
    return [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
  }

  function mount(containerId, listId, infoId) {
    const host = document.getElementById(containerId);
    const listEl = listId ? document.getElementById(listId) : null;
    const infoEl = infoId ? document.getElementById(infoId) : null;
    if (!host) return;

    fetch('data/map_data.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status))))
      .then((data) => {
        const { bbox, size } = data;
        const svg = el('svg', {
          viewBox: `0 0 ${size.w} ${size.h}`,
          class: 'map-svg',
          role: 'img',
          'aria-label': 'Векторная карта посёлка Верхнегрушевский по данным OpenStreetMap',
        });

        const gLand = el('g', { 'data-layer': 'land' });
        const gWater = el('g', { 'data-layer': 'water' });
        const gBuildings = el('g', { 'data-layer': 'buildings' });
        const gRoads = el('g', { 'data-layer': 'roads' });
        const gPois = el('g', { 'data-layer': 'pois' });

        // Boundary
        (data.boundary || []).forEach((ring) => {
          gLand.appendChild(
            el('polygon', {
              points: ptsStr(ring),
              fill: 'oklch(96% 0.02 85)',
              stroke: 'oklch(74% 0.14 75)',
              'stroke-width': 2,
              'stroke-dasharray': '8 5',
            })
          );
        });

        // Landuse polygons
        (data.landuses || []).forEach((lu) => {
          const fill = lu.cls === 'residential' ? 'oklch(93% 0.03 82)' : 'oklch(86% 0.05 140)';
          gLand.appendChild(el('polygon', { points: ptsStr(lu.pts), fill, opacity: '0.65' }));
        });

        // Ponds / rivers
        (data.waters || []).forEach((w) => {
          gWater.appendChild(
            el('polygon', {
              points: ptsStr(w.pts),
              fill: 'oklch(76% 0.06 230)',
              stroke: 'oklch(58% 0.08 230)',
              'stroke-width': 1,
            })
          );
        });
        (data.waterways || []).forEach((ww) => {
          gWater.appendChild(
            el('polyline', {
              points: ptsStr(ww.pts),
              fill: 'none',
              stroke: 'oklch(58% 0.09 230)',
              'stroke-width': ww.tunnel ? 2 : 3.5,
              'stroke-dasharray': ww.tunnel ? '4 4' : 'none',
              'stroke-linecap': 'round',
            })
          );
        });

        // Buildings
        (data.buildings || []).forEach((b) => {
          gBuildings.appendChild(
            el('polygon', {
              points: ptsStr(b.pts),
              fill: b.school ? 'oklch(54% 0.20 24)' : 'oklch(85% 0.04 75)',
              stroke: b.school ? 'oklch(27% 0.05 50)' : 'oklch(66% 0.05 60)',
              'stroke-width': b.school ? 1.5 : 0.7,
            })
          );
        });

        // Roads (keep references by street name for interactive highlight!)
        const roadGroups = new Map();
        const streetNames = new Set();
        (data.roads || []).forEach((r) => {
          const isMain = r.cls === 'primary' || r.cls === 'secondary';
          const isTert = r.cls === 'tertiary';
          const outer = el('polyline', {
            points: ptsStr(r.pts),
            fill: 'none',
            stroke: isMain ? 'oklch(27% 0.05 50)' : 'oklch(76% 0.05 70)',
            'stroke-width': isMain ? 6.5 : isTert ? 4 : 2.6,
            'stroke-linejoin': 'round',
            'stroke-linecap': 'round',
          });
          gRoads.appendChild(outer);
          if (isMain || isTert) {
            gRoads.appendChild(
              el('polyline', {
                points: ptsStr(r.pts),
                fill: 'none',
                stroke: isMain ? 'oklch(74% 0.14 75)' : 'oklch(98% 0.01 85)',
                'stroke-width': isMain ? 3.2 : 2,
                'stroke-linejoin': 'round',
                'stroke-linecap': 'round',
              })
            );
          }
          if (r.name) {
            streetNames.add(r.name);
            const hl = el('polyline', {
              points: ptsStr(r.pts),
              fill: 'none',
              stroke: 'oklch(54% 0.20 24)',
              'stroke-width': 6,
              'stroke-linejoin': 'round',
              'stroke-linecap': 'round',
              opacity: '0',
            });
            gRoads.appendChild(hl);
            if (!roadGroups.has(r.name)) roadGroups.set(r.name, []);
            roadGroups.get(r.name).push({ hl, pts: r.pts });
          }
        });
        const gStreetLabel = el('g', { 'data-layer': 'street-label' });
        gRoads.appendChild(gStreetLabel);

        // Subtle label for Grushevka river (from waterway midpoint)
        const riverLbl = (data.waterways || []).find((w) => w.name === 'Грушевка' && w.pts.length > 3);
        if (riverLbl) {
          const mid = riverLbl.pts[Math.floor(riverLbl.pts.length / 2)];
          const t = el('text', {
            x: mid[0] + 6,
            y: mid[1] - 6,
            fill: 'oklch(38% 0.09 230)',
            'font-family': 'PT Sans Narrow, sans-serif',
            'font-size': 13,
            'font-weight': 700,
          });
          t.textContent = 'р. Грушевка';
          gWater.appendChild(t);
        }

        // Resolve landmarks to exact XY
        const resolved = EXTRA_ADDRESS_LANDMARKS.map((lm) => {
          if (lm.lat && lm.lon) {
            return { ...lm, xy: project(lm.lat, lm.lon, bbox, size) };
          }
          const found = (data.pois || []).find((p) =>
            (lm.matchLabel && p.label.includes(lm.matchLabel)) ||
            (lm.matchKind && p.kind === lm.matchKind)
          );
          return found ? { ...lm, xy: found.xy } : null;
        }).filter(Boolean);

        const markerColor = {
          school: 'oklch(54% 0.20 24)',
          rail: 'oklch(27% 0.05 50)',
          bus: 'oklch(42% 0.09 155)',
          shop: 'oklch(62% 0.14 65)',
          center: 'oklch(27% 0.05 50)',
        };

        let activeId = resolved[0] ? resolved[0].id : null;
        const buttons = new Map();
        const markers = new Map();

        function selectLandmark(id) {
          activeId = id;
          const lm = resolved.find((x) => x.id === id);
          if (!lm) return;
          markers.forEach((g, k) => g.classList.toggle('is-selected', k === id));
          buttons.forEach((b, k) => b.setAttribute('aria-pressed', k === id ? 'true' : 'false'));
          if (infoEl) {
            infoEl.innerHTML = '';
            const h = document.createElement('strong');
            h.textContent = lm.label;
            const a = document.createElement('span');
            a.className = 'small';
            a.textContent = lm.addr;
            const n = document.createElement('span');
            n.textContent = lm.note;
            infoEl.append(h, a, n);
          }
        }

        resolved.forEach((lm, idx) => {
          const g = el('g', {
            class: 'map-poi',
            tabindex: '0',
            role: 'button',
            'aria-label': lm.label,
          });
          g.appendChild(
            el('circle', {
              cx: lm.xy[0],
              cy: lm.xy[1],
              r: lm.kind === 'school' ? 11 : 8.5,
              fill: markerColor[lm.kind] || 'oklch(27% 0.05 50)',
              stroke: 'oklch(97% 0.02 85)',
              'stroke-width': 2.5,
            })
          );
          const lbl = el('text', {
            x: lm.xy[0] + 13,
            y: lm.xy[1] + 4 + (lm.id === 'lm-ozon' ? 14 : 0),
            fill: 'oklch(27% 0.05 50)',
            'font-family': 'PT Sans Narrow, sans-serif',
            'font-size': 13,
            'font-weight': 700,
          });
          lbl.textContent = idx + 1;
          g.appendChild(lbl);
          g.addEventListener('click', () => selectLandmark(lm.id));
          g.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              selectLandmark(lm.id);
            }
          });
          gPois.appendChild(g);
          markers.set(lm.id, g);

          if (listEl) {
            const li = document.createElement('li');
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.setAttribute('aria-pressed', 'false');
            const tSpan = document.createElement('span');
            tSpan.className = 'map-list__title';
            tSpan.textContent = `${idx + 1}. ${lm.label}`;
            const sSpan = document.createElement('span');
            sSpan.className = 'map-list__sub';
            sSpan.textContent = lm.addr;
            btn.append(tSpan, sSpan);
            btn.addEventListener('click', () => selectLandmark(lm.id));
            li.appendChild(btn);
            listEl.appendChild(li);
            buttons.set(lm.id, btn);
          }
        });

        svg.append(gLand, gWater, gBuildings, gRoads, gPois);
        host.innerHTML = '';
        host.appendChild(svg);
        if (activeId) selectLandmark(activeId);

        // Layer toggles and street highlight picker inside closest .map-frame
        const frame = host.closest('.map-frame');
        if (frame) {
          frame.querySelectorAll('[data-map-toggle]').forEach((btn) => {
            const target = btn.dataset.mapToggle;
            const layerMap = { buildings: gBuildings, water: gWater, roads: gRoads };
            btn.addEventListener('click', () => {
              const pressed = btn.getAttribute('aria-pressed') !== 'true';
              btn.setAttribute('aria-pressed', pressed ? 'true' : 'false');
              if (layerMap[target]) {
                layerMap[target].style.opacity = pressed ? '1' : '0.12';
              }
            });
          });

          const streetSelect = frame.querySelector('[data-map-street]');
          const streetClear = frame.querySelector('[data-map-street-clear]');
          function clearStreetHighlight() {
            roadGroups.forEach((segs) => segs.forEach((s) => s.hl.setAttribute('opacity', '0')));
            gStreetLabel.innerHTML = '';
            if (streetSelect) streetSelect.value = '';
          }
          function highlightStreet(name) {
            roadGroups.forEach((segs) => segs.forEach((s) => s.hl.setAttribute('opacity', '0')));
            gStreetLabel.innerHTML = '';
            if (!name || !roadGroups.has(name)) return;
            const segs = roadGroups.get(name);
            let bestPt = null;
            let bestLen = -1;
            segs.forEach((s) => {
              s.hl.setAttribute('opacity', '1');
              if (s.pts.length > bestLen) {
                bestLen = s.pts.length;
                bestPt = s.pts[Math.floor(s.pts.length / 2)];
              }
            });
            gRoads.style.opacity = '1';
            const roadsBtn = frame.querySelector('[data-map-toggle="roads"]');
            if (roadsBtn) roadsBtn.setAttribute('aria-pressed', 'true');
            if (bestPt) {
              const labelText = name;
              const estW = Math.max(96, labelText.length * 7.8 + 18);
              const lx = Math.max(8, Math.min(size.w - estW - 8, bestPt[0] - estW / 2));
              const ly = Math.max(10, Math.min(size.h - 32, bestPt[1] - 32));
              gStreetLabel.appendChild(
                el('rect', {
                  x: lx,
                  y: ly,
                  width: estW,
                  height: 24,
                  rx: 4,
                  fill: 'oklch(27% 0.05 50)',
                  stroke: 'oklch(86% 0.12 80)',
                  'stroke-width': 1.5,
                })
              );
              const t = el('text', {
                x: lx + estW / 2,
                y: ly + 16,
                'text-anchor': 'middle',
                fill: 'oklch(97% 0.02 85)',
                'font-family': 'PT Sans Narrow, sans-serif',
                'font-size': 13,
                'font-weight': 700,
              });
              t.textContent = labelText;
              gStreetLabel.appendChild(t);
            }
            if (infoEl) {
              infoEl.innerHTML = '';
              const h = document.createElement('strong');
              h.textContent = name;
              const n = document.createElement('span');
              n.className = 'small';
              n.textContent = `Подсвечено сегментов в OpenStreetMap: ${segs.length}`;
              infoEl.append(h, n);
            }
          }
          if (streetSelect) {
            const sortedStreets = [...streetNames].sort((a, b) => a.localeCompare(b, 'ru'));
            sortedStreets.forEach((sn) => {
              const opt = document.createElement('option');
              opt.value = sn;
              opt.textContent = sn;
              streetSelect.appendChild(opt);
            });
            streetSelect.addEventListener('change', () => highlightStreet(streetSelect.value));
          }
          if (streetClear) {
            streetClear.addEventListener('click', () => {
              clearStreetHighlight();
              if (activeId) selectLandmark(activeId);
            });
          }
        }
      })
      .catch(() => {
        host.innerHTML = '<p style="padding:24px;">Не удалось загрузить векторный слой OpenStreetMap (data/map_data.json).</p>';
      });
  }

  return { mount };
})();
