"""Real sampling frame for the (simulated) store audit, from OpenStreetMap (ODbL, (c) OpenStreetMap contributors).

Source: Geofabrik regional extracts (kanto 525 MB, kansai 356 MB, hokkaido 190 MB, kyushu 319 MB; files of 24 Nov 2026),
downloaded once into data/raw/ and read with pyosmium. Overpass was tried first (small tiles, 1 request / 10 s) but returned
502 even on 0.045-degree tiles in central Tokyo and answered too slowly elsewhere, so the planned fallback is used.
Kept: supermarkets, convenience stores (konbini), drugstores (shop=chemist), coffee shops/roasters (shop=coffee)
and cafes (amenity=cafe, used only to count cafe chains). Nodes AND ways (a store may be drawn as a building).

Privacy: names, addresses, OSM ids and coordinates are never published. Independent stores get an anonymous id;
only chains keep their brand, and only as outlet COUNTS. Coordinates are rounded to 0.01 deg in data/raw/ (internal).
Outputs: data/public/osm_points_anon.csv (point_id, city, channel, is_chain), data/public/osm_chain_counts.csv (counts)
Run from the repository root:  python src/osm_frame.py
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from common import PUBLIC, RAW

sys.stdout.reconfigure(encoding="utf-8")
# approximate city areas (south, west, north, east)
CITY_BOX = {"Tokyo": (35.53, 139.56, 35.82, 139.92), "Osaka": (34.58, 135.40, 34.76, 135.58),
            "Kyoto": (34.93, 135.68, 35.07, 135.82), "Sapporo": (42.98, 141.25, 43.12, 141.45),
            "Fukuoka": (33.53, 130.33, 33.66, 130.47)}
CHANNEL = {("shop", "supermarket"): "supermarket", ("shop", "convenience"): "convenience",
           ("shop", "chemist"): "drugstore", ("shop", "coffee"): "coffee_specialist", ("amenity", "cafe"): "cafe"}


REGION = {"Tokyo": "kanto", "Osaka": "kansai", "Kyoto": "kansai", "Sapporo": "hokkaido", "Fukuoka": "kyushu"}


def pbf_elements(path, boxes: dict) -> dict[str, list[dict]]:
    """Same shape as Overpass elements (type, id, tags, lat/lon or center), per city box, from a Geofabrik extract."""
    import osmium  # noqa: PLC0415
    out = {c: [] for c in boxes}
    fp = (osmium.FileProcessor(str(path)).with_locations()
          .with_filter(osmium.filter.KeyFilter("shop", "amenity")))
    for o in fp:
        if o.is_relation():
            continue
        t = dict(o.tags)
        if not any(t.get(k) == v for k, v in CHANNEL):
            continue
        if o.is_node():
            lat, lon = o.location.lat, o.location.lon
            el = {"type": "node", "id": o.id, "tags": t, "lat": lat, "lon": lon}
        else:
            locs = [(nd.lat, nd.lon) for nd in o.nodes if nd.location.valid()]
            if not locs:
                continue
            lat, lon = sum(a for a, _ in locs) / len(locs), sum(b for _, b in locs) / len(locs)
            el = {"type": "way", "id": o.id, "tags": t, "center": {"lat": lat, "lon": lon}}
        for c, (s, w, n, e) in boxes.items():
            if s <= lat <= n and w <= lon <= e:
                out[c].append(el)
    return out


def main() -> None:
    rows, cover = [], []
    for city, box in CITY_BOX.items():
        n0 = len(rows)
        cache = RAW / f"{city.lower()}_elements.json"
        if not cache.exists():
            reg = REGION[city]
            found = pbf_elements(RAW / f"{reg}-latest.osm.pbf", {c: CITY_BOX[c] for c, r in REGION.items() if r == reg})
            for c, els in found.items():
                (RAW / f"{c.lower()}_elements.json").write_text(json.dumps(els), encoding="utf-8")
        elements = json.loads(cache.read_text(encoding="utf-8"))
        cover.append({"city": city, "source": f"Geofabrik {REGION[city]} extract (24 Nov 2026)",
                      "box_south_west_north_east": " ".join(map(str, box))})
        for el in elements:
            t = el.get("tags", {})
            ch = next((v for (k, val), v in CHANNEL.items() if t.get(k) == val), None)
            if not ch:
                continue
            lat = el.get("lat", el.get("center", {}).get("lat"))
            lon = el.get("lon", el.get("center", {}).get("lon"))
            brand = t.get("brand:en") or t.get("brand")
            rows.append({"osm": f'{el["type"][0]}{el["id"]}', "city": city, "channel": ch,
                         "wikidata": t.get("brand:wikidata"), "brand": brand,
                         "lat": round(lat, 2) if lat else None, "lon": round(lon, 2) if lon else None})
        print(city, len(rows) - n0, "elements")
    pd.DataFrame(cover).to_csv(PUBLIC / "osm_coverage.csv", index=False)
    df = pd.DataFrame(rows).drop_duplicates("osm")  # tiles share edges
    # a chain = a brand with a wikidata id, or a brand tag carried by >= 10 outlets in the frame
    df["brand_key"] = df["wikidata"].fillna(df["brand"])
    size = df.groupby("brand_key")["osm"].transform("count")
    df["is_chain"] = df["brand_key"].notna() & (df["wikidata"].notna() | (size >= 10))
    label = (df[df.is_chain].groupby("brand_key")["brand"].agg(lambda s: s.dropna().mode().iat[0] if s.notna().any() else None))
    df["chain"] = df["brand_key"].map(label).where(df["is_chain"])
    df.loc[df.is_chain & df.chain.isna(), "chain"] = "unnamed chain"
    # point ids in a random, UNSEEDED order: numbering by OSM id would let anyone holding the same extract map an
    # anonymous audit store back to a real shop. The published osm_points_anon.csv is the frozen frame of the study.
    df = df.sample(frac=1).reset_index(drop=True)
    df["point_id"] = [f"P{i:05d}" for i in range(1, len(df) + 1)]
    RAW.mkdir(parents=True, exist_ok=True)
    df[["point_id", "osm", "city", "channel", "chain", "lat", "lon"]].to_csv(RAW / "osm_points_internal.csv", index=False)
    df = df.sort_values("point_id")
    # per-point file: chain FLAG only (a chain name next to a point would let a simulated price be linked to a real chain)
    df["is_chain"] = df["chain"].notna()
    df[["point_id", "city", "channel", "is_chain"]].to_csv(PUBLIC / "osm_points_anon.csv", index=False)
    cc = (df[df.chain.notna()].groupby(["channel", "chain", "city"]).size().rename("outlets").reset_index())
    cc.to_csv(PUBLIC / "osm_chain_counts.csv", index=False)
    print("frame:", df.shape, df.groupby("channel").size().to_dict(), "chains:", cc.chain.nunique())


if __name__ == "__main__":
    main()
