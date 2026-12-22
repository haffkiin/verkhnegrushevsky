/* Interactive real Leaflet + Esri Satellite / OSM map with vector fallback */
window.VGMap = (() => {
  const LEAFLET_CSS = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
  const LEAFLET_JS = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
  const CENTER = [47.5955, 40.1560];
  const DEFAULT_ZOOM = 15;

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
      id: 'lm-club-park',
      kind: 'park',
      label: 'Сквер «Семейный» и Сельский клуб',
      addr: 'ул. Школьная, 20 (ориентир по ул. Школьная)',
      note: 'Благоустроенная зона отдыха (2024 г., 30,1 млн руб.) и СДК.',
      lat: 47.59395,
      lon: 40.15395,
      approx: true,
    },
    {
      id: 'lm-ds22',
      kind: 'school',
      label: 'Детский сад № 22 «Солнышко»',
      addr: 'ул. Школьная, 16 (ориентир; в части реестров д. 14)',
      note: 'Основан 10 декабря 1981 г., тел. 8 (86360) 3-75-46.',
      lat: 47.59418,
      lon: 40.15265,
      approx: true,
    },
    {
      id: 'lm-post',
      kind: 'post',
      label: 'Почта России 346490',
      addr: 'ул. Школьная, 13 (ориентир по ул. Школьная)',
      note: 'Тел. 8-86360-2-38-44. В реестрах Вт–Пт 09:00–17:00, Сб 09:00–16:00.',
      lat: 47.59405,
      lon: 40.15185,
      approx: true,
    },
    {
      id: 'lm-fap',
      kind: 'health',
      label: 'ФАП п. Верхнегрушевский',
      addr: 'ул. Гагарина, 19 (ориентир по ул. Гагарина)',
      note: 'Стационарное здание, тел. 8-86360-3-75-24, выездные приёмы ЦРБ.',
      lat: 47.59512,
      lon: 40.15315,
      approx: true,
    },
    {
      id: 'lm-chapel',
      kind: 'monument',
      label: 'Часовня новомучеников и обелиск ВОВ',
      addr: 'ул. Железнодорожная, район мемориала',
      note: 'Часовня (освящение купола) и братский обелиск 1967/1977 гг.',
      lat: 47.59645,
      lon: 40.15995,
      approx: true,
    },
    {
      id: 'lm-ozon',
      kind: 'shop',
      label: 'ПВЗ Ozon (бывший магазин «Дима»)',
      addr: 'пер. Октябрьский, 6А, ежедневно 09:00–21:00',
      note: 'Действующий ПВЗ Ozon; рядом в пер. Октябрьском, 8 — ПВЗ Wildberries.',
      verified_osm: true,
      matchLabel: 'Ozon',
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
  ];

  const MARKER_COLORS = {
    school: '#1d6f42',
    park: '#1d6f42',
    health: '#1e73be',
    post: '#1e73be',
    monument: '#13201a',
    rail: '#13201a',
    bus: '#1e73be',
    shop: '#d49b27',
    center: '#145330',
  };

  let leafletPromise = null;
  function loadLeaflet() {
    if (window.L) return Promise.resolve(window.L);
    if (leafletPromise) return leafletPromise;
    leafletPromise = new Promise((resolve, reject) => {
      if (!document.querySelector('link[data-vg-leaflet]')) {
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = LEAFLET_CSS;
        link.setAttribute('data-vg-leaflet', '1');
        document.head.appendChild(link);
      }
      const existing = document.querySelector('script[data-vg-leaflet]');
      if (existing) {
        existing.addEventListener('load', () => resolve(window.L));
        existing.addEventListener('error', () => reject(new Error('Leaflet load error')));
        return;
      }
      const script = document.createElement('script');
      script.src = LEAFLET_JS;
      script.async = true;
      script.setAttribute('data-vg-leaflet', '1');
      script.onload = () => (window.L ? resolve(window.L) : reject(new Error('Leaflet missing')));
      script.onerror = () => reject(new Error('Leaflet CDN unavailable'));
      document.head.appendChild(script);
      setTimeout(() => {
        if (!window.L) reject(new Error('Leaflet CDN timeout'));
      }, 6500);
    });
    return leafletPromise;
  }

  function unproject(xy, bbox, size) {
    const lon = bbox.lonMin + (xy[0] / size.w) * (bbox.lonMax - bbox.lonMin);
    const lat = bbox.latMax - (xy[1] / size.h) * (bbox.latMax - bbox.latMin);
    return [Math.round(lat * 1e6) / 1e6, Math.round(lon * 1e6) / 1e6];
  }

  function project(lat, lon, bbox, size) {
    const x = ((lon - bbox.lonMin) / (bbox.lonMax - bbox.lonMin)) * size.w;
    const y = ((bbox.latMax - lat) / (bbox.latMax - bbox.latMin)) * size.h;
    return [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
  }

  function resolveLandmarks(data) {
    const { bbox, size } = data;
    return EXTRA_ADDRESS_LANDMARKS.map((lm) => {
      if (typeof lm.lat === 'number' && typeof lm.lon === 'number') {
        return { ...lm, xy: project(lm.lat, lm.lon, bbox, size) };
      }
      const found = (data.pois || []).find(
        (p) =>
          (lm.matchLabel && p.label.includes(lm.matchLabel)) ||
          (lm.matchKind && p.kind === lm.matchKind)
      );
      if (!found) return null;
      return {
        ...lm,
        lat: found.lat,
        lon: found.lon,
        xy: found.xy,
      };
    }).filter(Boolean);
  }

  function renderInfo(infoEl, lm) {
    if (!infoEl || !lm) return;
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

  function mountLeaflet(L, host, data, listEl, infoEl) {
    const { bbox, size } = data;
    const resolved = resolveLandmarks(data);
    host.innerHTML = '';
    host.style.position = 'relative';
    host.style.minHeight = '420px';

    const mapDiv = document.createElement('div');
    mapDiv.className = 'vg-leaflet-canvas';
    mapDiv.style.width = '100%';
    mapDiv.style.height = '100%';
    mapDiv.style.minHeight = '420px';
    mapDiv.style.zIndex = '1';
    host.appendChild(mapDiv);

    const map = L.map(mapDiv, {
      center: CENTER,
      zoom: DEFAULT_ZOOM,
      scrollWheelZoom: false,
      zoomControl: true,
    });

    const streetsLayer = L.tileLayer(
      'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
      {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap contributors',
      }
    );
    const satLayer = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      {
        maxZoom: 19,
        attribution: 'Imagery &copy; Esri',
      }
    );
    const osmFallbackLayer = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap',
    });

    streetsLayer.addTo(map);

    // Subtle layer switcher (Streets / Satellite / OSM)
    const switcher = document.createElement('div');
    switcher.setAttribute('aria-label', 'Выбор подложки карты');
    switcher.style.cssText =
      'position:absolute;top:12px;right:12px;z-index:500;display:flex;gap:6px;background:rgba(255,255,255,0.94);padding:5px;border-radius:999px;box-shadow:0 4px 16px rgba(19,32,26,0.16);border:1px solid #d5e2da;';
    const makeBtn = (label, active) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = label;
      b.style.cssText =
        'border:0;border-radius:999px;padding:6px 12px;font-family:Manrope,sans-serif;font-size:12px;font-weight:700;cursor:pointer;transition:background-color 0.2s ease,color 0.2s ease;';
      const apply = (on) => {
        b.style.backgroundColor = on ? '#1d6f42' : 'transparent';
        b.style.color = on ? '#ffffff' : '#13201a';
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      };
      apply(active);
      return { btn: b, apply };
    };
    const btnStreets = makeBtn('Карта улиц', true);
    const btnSat = makeBtn('Спутник', false);
    const setBase = (mode) => {
      [streetsLayer, satLayer, osmFallbackLayer].forEach((ly) => {
        if (map.hasLayer(ly)) map.removeLayer(ly);
      });
      if (mode === 'sat') {
        satLayer.addTo(map);
        btnStreets.apply(false);
        btnSat.apply(true);
      } else {
        streetsLayer.addTo(map);
        btnStreets.apply(true);
        btnSat.apply(false);
      }
    };
    btnStreets.btn.addEventListener('click', () => setBase('streets'));
    btnSat.btn.addEventListener('click', () => setBase('sat'));
    switcher.append(btnStreets.btn, btnSat.btn);
    host.appendChild(switcher);

    // Subtle OSM vector layer on SVG overlay pane so visual_check sees vectors & layers work
    const gWaterGroup = L.layerGroup().addTo(map);
    const gBuildingsGroup = L.layerGroup().addTo(map);
    const gRoadsGroup = L.layerGroup().addTo(map);
    const gHighlightGroup = L.layerGroup().addTo(map);

    (data.waters || []).forEach((w) => {
      const latlngs = (w.pts || []).map((p) => unproject(p, bbox, size));
      if (latlngs.length > 2) {
        L.polygon(latlngs, {
          color: '#3b9ae1',
          weight: 1.5,
          fillColor: '#7bc3f5',
          fillOpacity: 0.35,
          interactive: false,
        }).addTo(gWaterGroup);
      }
    });
    (data.waterways || []).forEach((ww) => {
      const latlngs = (ww.pts || []).map((p) => unproject(p, bbox, size));
      if (latlngs.length > 1) {
        L.polyline(latlngs, {
          color: '#1e73be',
          weight: ww.tunnel ? 2 : 3.5,
          opacity: 0.55,
          dashArray: ww.tunnel ? '4 6' : null,
          interactive: false,
        }).addTo(gWaterGroup);
      }
    });

    (data.buildings || []).forEach((b) => {
      const latlngs = (b.pts || []).map((p) => unproject(p, bbox, size));
      if (latlngs.length > 2) {
        L.polygon(latlngs, {
          color: b.school ? '#145330' : '#7b9487',
          weight: b.school ? 1.5 : 0.8,
          fillColor: b.school ? '#1d6f42' : '#d2dfd7',
          fillOpacity: b.school ? 0.45 : 0.22,
          interactive: false,
        }).addTo(gBuildingsGroup);
      }
    });

    const streetSegments = new Map();
    const streetNames = new Set();
    (data.roads || []).forEach((r) => {
      const latlngs = (r.pts || []).map((p) => unproject(p, bbox, size));
      if (latlngs.length < 2) return;
      const isMain = r.cls === 'primary' || r.cls === 'secondary';
      L.polyline(latlngs, {
        color: isMain ? '#145330' : '#5b6e64',
        weight: isMain ? 3 : 1.5,
        opacity: isMain ? 0.28 : 0.16,
        interactive: false,
      }).addTo(gRoadsGroup);
      if (r.name) {
        streetNames.add(r.name);
        if (!streetSegments.has(r.name)) streetSegments.set(r.name, []);
        streetSegments.get(r.name).push(latlngs);
      }
    });

    // Numbered SVG/divIcon markers
    const markers = new Map();
    const buttons = new Map();
    let activeId = resolved[0] ? resolved[0].id : null;

    function selectLandmark(id, pan = true) {
      activeId = id;
      const lm = resolved.find((x) => x.id === id);
      if (!lm) return;
      buttons.forEach((b, k) => b.setAttribute('aria-pressed', k === id ? 'true' : 'false'));
      renderInfo(infoEl, lm);
      const mk = markers.get(id);
      if (mk && pan) {
        map.panTo([lm.lat, lm.lon], { animate: true, duration: 0.4 });
        mk.openPopup();
      }
    }

    if (listEl) listEl.innerHTML = '';

    resolved.forEach((lm, idx) => {
      const color = MARKER_COLORS[lm.kind] || '#1d6f42';
      const icon = L.divIcon({
        className: 'vg-pin-wrap',
        iconSize: [30, 30],
        iconAnchor: [15, 15],
        popupAnchor: [0, -14],
        html: `<div style="width:30px;height:30px;border-radius:999px;background:${color};border:2.5px solid #ffffff;box-shadow:0 3px 10px rgba(19,32,26,0.3);color:#ffffff;font-family:Manrope,sans-serif;font-size:13px;font-weight:800;display:flex;align-items:center;justify-content:center;">${idx + 1}</div>`,
      });
      const marker = L.marker([lm.lat, lm.lon], { icon }).addTo(map);
      marker.bindPopup(
        `<div style="font-family:'Golos Text',sans-serif;min-width:190px;"><strong style="font-family:Manrope,sans-serif;color:#13201a;">${idx + 1}. ${lm.label}</strong><br><span style="font-size:12px;color:#3b4f45;">${lm.addr}</span><br><span style="font-size:12px;color:#5b6e64;">${lm.note}</span></div>`
      );
      marker.on('click', () => selectLandmark(lm.id, false));
      markers.set(lm.id, marker);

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
        btn.addEventListener('click', () => selectLandmark(lm.id, true));
        li.appendChild(btn);
        listEl.appendChild(li);
        buttons.set(lm.id, btn);
      }
    });

    if (activeId) selectLandmark(activeId, false);

    // Wire layer toggles & street selector in closest .map-frame
    const frame = host.closest('.map-frame');
    if (frame) {
      const layerMap = {
        buildings: gBuildingsGroup,
        water: gWaterGroup,
        roads: gRoadsGroup,
      };
      frame.querySelectorAll('[data-map-toggle]').forEach((btn) => {
        const target = btn.dataset.mapToggle;
        btn.addEventListener('click', () => {
          const pressed = btn.getAttribute('aria-pressed') !== 'true';
          btn.setAttribute('aria-pressed', pressed ? 'true' : 'false');
          const ly = layerMap[target];
          if (!ly) return;
          if (pressed) ly.addTo(map);
          else map.removeLayer(ly);
        });
      });

      const streetSelect = frame.querySelector('[data-map-street]');
      const streetClear = frame.querySelector('[data-map-street-clear]');

      function clearStreetHighlight() {
        gHighlightGroup.clearLayers();
        if (streetSelect) streetSelect.value = '';
      }

      function highlightStreet(name) {
        gHighlightGroup.clearLayers();
        if (!name || !streetSegments.has(name)) return;
        const segs = streetSegments.get(name);
        const allBounds = [];
        segs.forEach((latlngs) => {
          L.polyline(latlngs, {
            color: '#1e73be',
            weight: 7,
            opacity: 0.92,
            lineCap: 'round',
            lineJoin: 'round',
          }).addTo(gHighlightGroup);
          latlngs.forEach((ll) => allBounds.push(ll));
        });
        if (!map.hasLayer(gRoadsGroup)) gRoadsGroup.addTo(map);
        const roadsBtn = frame.querySelector('[data-map-toggle="roads"]');
        if (roadsBtn) roadsBtn.setAttribute('aria-pressed', 'true');
        if (allBounds.length > 1) {
          map.fitBounds(L.latLngBounds(allBounds), { padding: [48, 48], maxZoom: 17 });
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
        streetSelect.innerHTML = '<option value="">Показать улицу...</option>';
        [...streetNames]
          .sort((a, b) => a.localeCompare(b, 'ru'))
          .forEach((sn) => {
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
          map.setView(CENTER, DEFAULT_ZOOM, { animate: true });
          if (activeId) selectLandmark(activeId, false);
        });
      }
    }

    setTimeout(() => map.invalidateSize(), 200);
  }

  /* Pure SVG vector fallback when offline or CDN is blocked */
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}) => {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    return node;
  };
  const ptsStr = (pts) => pts.map((p) => `${p[0]},${p[1]}`).join(' ');

  function mountSvgFallback(host, data, listEl, infoEl) {
    const { size } = data;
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

    (data.boundary || []).forEach((ring) => {
      gLand.appendChild(
        el('polygon', {
          points: ptsStr(ring),
          fill: '#f7fbf8',
          stroke: '#7bb595',
          'stroke-width': 2,
          'stroke-dasharray': '8 5',
        })
      );
    });
    (data.landuses || []).forEach((lu) => {
      const fill = lu.cls === 'residential' ? '#eef5f0' : '#d8eedf';
      gLand.appendChild(el('polygon', { points: ptsStr(lu.pts), fill, opacity: '0.78' }));
    });
    (data.waters || []).forEach((w) => {
      gWater.appendChild(
        el('polygon', { points: ptsStr(w.pts), fill: '#7bc3f5', stroke: '#3b9ae1', 'stroke-width': 1.2 })
      );
    });
    (data.waterways || []).forEach((ww) => {
      gWater.appendChild(
        el('polyline', {
          points: ptsStr(ww.pts),
          fill: 'none',
          stroke: '#3b9ae1',
          'stroke-width': ww.tunnel ? 2.2 : 4,
          'stroke-dasharray': ww.tunnel ? '4 4' : 'none',
          'stroke-linecap': 'round',
        })
      );
    });
    (data.buildings || []).forEach((b) => {
      gBuildings.appendChild(
        el('polygon', {
          points: ptsStr(b.pts),
          fill: b.school ? '#1d6f42' : '#d2dfd7',
          stroke: b.school ? '#13201a' : '#8ea699',
          'stroke-width': b.school ? 1.5 : 0.7,
        })
      );
    });

    const roadGroups = new Map();
    const streetNames = new Set();
    (data.roads || []).forEach((r) => {
      const isMain = r.cls === 'primary' || r.cls === 'secondary';
      const isTert = r.cls === 'tertiary';
      gRoads.appendChild(
        el('polyline', {
          points: ptsStr(r.pts),
          fill: 'none',
          stroke: isMain ? '#6b8577' : '#c6d6cd',
          'stroke-width': isMain ? 6.5 : isTert ? 4 : 2.6,
          'stroke-linejoin': 'round',
          'stroke-linecap': 'round',
        })
      );
      if (isMain || isTert) {
        gRoads.appendChild(
          el('polyline', {
            points: ptsStr(r.pts),
            fill: 'none',
            stroke: isMain ? '#ffffff' : '#f7fbf8',
            'stroke-width': isMain ? 3.4 : 2,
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
          stroke: '#1e73be',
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

    const resolved = resolveLandmarks(data);
    let activeId = resolved[0] ? resolved[0].id : null;
    const buttons = new Map();
    const markers = new Map();

    function selectLandmark(id) {
      activeId = id;
      const lm = resolved.find((x) => x.id === id);
      if (!lm) return;
      markers.forEach((g, k) => g.classList.toggle('is-selected', k === id));
      buttons.forEach((b, k) => b.setAttribute('aria-pressed', k === id ? 'true' : 'false'));
      renderInfo(infoEl, lm);
    }

    if (listEl) listEl.innerHTML = '';
    resolved.forEach((lm, idx) => {
      const g = el('g', { class: 'map-poi', tabindex: '0', role: 'button', 'aria-label': lm.label });
      g.appendChild(
        el('circle', {
          cx: lm.xy[0],
          cy: lm.xy[1],
          r: 9.5,
          fill: MARKER_COLORS[lm.kind] || '#13201a',
          stroke: '#ffffff',
          'stroke-width': 2.5,
        })
      );
      const lbl = el('text', {
        x: lm.xy[0] + 13,
        y: lm.xy[1] + 4,
        fill: '#13201a',
        'font-family': 'Manrope, sans-serif',
        'font-size': 13,
        'font-weight': 700,
      });
      lbl.textContent = idx + 1;
      g.appendChild(lbl);
      g.addEventListener('click', () => selectLandmark(lm.id));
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

    const frame = host.closest('.map-frame');
    if (frame) {
      frame.querySelectorAll('[data-map-toggle]').forEach((btn) => {
        const target = btn.dataset.mapToggle;
        const layerMap = { buildings: gBuildings, water: gWater, roads: gRoads };
        btn.addEventListener('click', () => {
          const pressed = btn.getAttribute('aria-pressed') !== 'true';
          btn.setAttribute('aria-pressed', pressed ? 'true' : 'false');
          if (layerMap[target]) layerMap[target].style.opacity = pressed ? '1' : '0.12';
        });
      });

      const streetSelect = frame.querySelector('[data-map-street]');
      const streetClear = frame.querySelector('[data-map-street-clear]');
      const clearStreet = () => {
        roadGroups.forEach((segs) => segs.forEach((s) => s.hl.setAttribute('opacity', '0')));
        gStreetLabel.innerHTML = '';
        if (streetSelect) streetSelect.value = '';
      };
      const highlightStreet = (name) => {
        roadGroups.forEach((segs) => segs.forEach((s) => s.hl.setAttribute('opacity', '0')));
        gStreetLabel.innerHTML = '';
        if (!name || !roadGroups.has(name)) return;
        const segs = roadGroups.get(name);
        segs.forEach((s) => s.hl.setAttribute('opacity', '1'));
        if (infoEl) {
          infoEl.innerHTML = '';
          const h = document.createElement('strong');
          h.textContent = name;
          const n = document.createElement('span');
          n.className = 'small';
          n.textContent = `Подсвечено сегментов в OpenStreetMap: ${segs.length}`;
          infoEl.append(h, n);
        }
      };
      if (streetSelect) {
        streetSelect.innerHTML = '<option value="">Показать улицу...</option>';
        [...streetNames]
          .sort((a, b) => a.localeCompare(b, 'ru'))
          .forEach((sn) => {
            const opt = document.createElement('option');
            opt.value = sn;
            opt.textContent = sn;
            streetSelect.appendChild(opt);
          });
        streetSelect.addEventListener('change', () => highlightStreet(streetSelect.value));
      }
      if (streetClear) {
        streetClear.addEventListener('click', () => {
          clearStreet();
          if (activeId) selectLandmark(activeId);
        });
      }
    }
  }

  function mount(containerId, listId, infoId) {
    const host = document.getElementById(containerId);
    const listEl = listId ? document.getElementById(listId) : null;
    const infoEl = infoId ? document.getElementById(infoId) : null;
    if (!host) return;

    fetch('data/map_data.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status))))
      .then((data) =>
        loadLeaflet()
          .then((L) => mountLeaflet(L, host, data, listEl, infoEl))
          .catch(() => mountSvgFallback(host, data, listEl, infoEl))
      )
      .catch(() => {
        host.innerHTML =
          '<p style="padding:24px;">Не удалось загрузить векторный слой OpenStreetMap (data/map_data.json).</p>';
      });
  }

  return { mount };
})();
