import hashlib
import json
import urllib.request
from pathlib import Path
from PIL import Image

OUT = Path("site/assets/photos")

ITEMS = [
    # DS-22 Solnyshko after major renovation (public217173712_1125)
    ("vk-ds22-renovation-1", "https://sun9-62.userapi.com/s/v1/ig2/cJWk-IOhypLAAYX_vslYkMmcO4acjVu9p-Ytu-UBJ92c0m7fgB5Npy3XOyr1yUvL3n4i-ZimvWMYt4BiEB3O2AkI.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960&from=bu&u=w9va_NYpjfsyDvQqGTnK3ISx0SRVEbE0HsroBcpdc9A&cs=540x0", "https://vk.ru/wall-217173712_1125"),
    ("vk-ds22-renovation-2", "https://sun9-16.userapi.com/s/v1/ig2/Sxw5gri66qhkLcu4bVrLl_EOKaVlpLqG8SRZyEjUdvikKOIksuJ-lIWfQXkdzMVDoQV1V3R54_gnKOA5UWIkS1uu1cIzZw.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960&from=bu&u=ADMAhVItcJ2wc-tozV0VeyaKHuIelSFQhAbo_T9FZG8&cs=540x0", "https://vk.ru/wall-217173712_1125"),
    ("vk-ds22-renovation-3", "https://sun9-66.userapi.com/s/v1/ig2/HRZpqqBeERcVhrcHjqFrkuaMOCZSmERW52EFC1AvxzOEPFa3fU699RikSC3CaovShVbDKajiNO8B9f-hB7Tuaue5lDFu3Q.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=HKmsJdW7VmY4JwEmZkRVbTCE_7vv8viS_EpmK6PxAMI&cs=540x0", "https://vk.ru/wall-217173712_1125"),
    ("vk-ds22-renovation-4", "https://sun9-51.userapi.com/s/v1/ig2/BbNBDqGv5YqYjRuwxPnx1ZQnN6G4NXOJ1rSDpA0LGY05v2yKv3oTGyIgT2B8k0Avk3PTEG2sS6N3Bi6YGqRSdWgjFREX8g.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1920x1440&from=bu&u=-yF4Kej_IbLiAJC4HDckyloiCokAxEM2inX2XC9kgXU&cs=540x0", "https://vk.ru/wall-217173712_1125"),
    # Semeyny square 2023 design plan (public212596723_167)
    ("vk-semeyny-plan-2023", "https://sun9-61.vkuserphoto.ru/s/v1/ig2/D4FfYb8rL5k_duuixtB5RJMha7pNQD5ifordexTU13NyF6slWxmhf9aKnbqTufv3c4B9V0HLXqbSf4mDs72kcWtO.jpg?quality=95&as=32x42,48x63,72x95,108x142,160x211,240x316,360x474,480x633,540x712,640x843,720x949,749x987&from=bu&u=VgASeQYFmts3KUR-Ys-33sizzM5xq7NJ_kj4X4F3hEc&cs=749x0", "https://vk.ru/wall-212596723_167"),
    # Tree planting day (public211826121_111)
    ("vk-youth-trees-1", "https://sun9-4.vkuserphoto.ru/s/v1/ig2/Gh-D4B2ens4K96uhcsSwigoNkzeZGzIPqiOo4aXTSoFeYeb6fRR5qiaD0HO_7T8ZLqXxrwqFuwisElDiqVrcq-Oy.jpg?quality=95&as=32x22,48x32,72x48,108x73,160x108,240x161,360x242,480x323,540x363,640x430,720x484,989x665&from=bu&u=hiWP4bwprZBg3J-jAU5c7-ziThFDYYEWKLSbKVkCaUE&cs=989x0", "https://vk.ru/wall-211826121_111"),
    ("vk-youth-trees-2", "https://sun9-84.vkuserphoto.ru/s/v1/ig2/DX29sOMKSiq4MQsCDPzJBwp2AffmjYS8ysczCnIpLCIWo-JyR5nMWwQyH74uagN8p_7UozbSp7XKZHoLcQ46V6cQ.jpg?quality=95&as=32x22,48x32,72x48,108x73,160x108,240x162,360x242,480x323,540x363,640x431,720x485,997x671&from=bu&u=Cz1D-AaITBm3D5BlhkSYFgGVfkgJjAzerDp4fRVrx-A&cs=997x0", "https://vk.ru/wall-211826121_111"),
    # School museum "Ugolki Rodiny" (wall-211382737_1850)
    ("vk-museum-1", "https://sun9-50.vkuserphoto.ru/s/v1/ig2/el4AwcTBMe94xjb3GkjSiMMNc1Wd2_OKBtAWQJCaqpuAGY19d7UmykgCBhBqfjaw0i69PHSdZRgDRKCIAq9e2jb5.jpg?quality=95&crop=0,0,1156,867&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1156x867&from=bu&u=ayJhJJ9XIAYVlnmwkj5iFlV9azu6CSSBv3iiohoitXE&cs=640x0", "https://vk.ru/wall-211382737_1850"),
    ("vk-museum-2", "https://sun9-69.vkuserphoto.ru/s/v1/ig2/egKF7mz4elcAKEp3P-zZv-2Qo4V8Zz9Mu15c6o48Bt0fFupD0ozaP-BegYzIQS6CUDrotid4GSYGyvHa_hDuLQGplkNzew.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1156x867&from=bu&u=mrsdMyszBgYyzeZTEFaVj7hFanrZ7gL2BuwIC7VjNmE&cs=640x0", "https://vk.ru/wall-211382737_1850"),
    ("vk-museum-3", "https://sun9-70.vkuserphoto.ru/s/v1/ig2/0O00prGsu8dxiKaP0n20C5fiFEr4zccCd6E0Kg71u8caPWVQpgRpK9tfwFMVGzkEmBOOe2TPo0D8vmFcC_79Kh2X.jpg?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1156x867&from=bu&u=2QzLVEY4eW7Dfqe_p5EnFDycbYt7fJwY-hjvzj41RgE&cs=640x0", "https://vk.ru/wall-211382737_1850"),
    # Bike tour "Doroga Pamyati" May 2025 (wall-224120017_133)
    ("vk-biketour-obelisk-1", "https://sun9-85.userapi.com/s/v1/ig2/5t72M4UA8U_NjGhZ_MkaK_wxfodmJOOq79Gn4pY1DVQQRv6d_iKmc12wZ5P1HcS89yp1xAo49oZi7g5ujyW2-_i7.jpg?quality=95&as=32x43,48x64,72x96,108x143,160x213,240x319,360x478,480x638,540x717,640x850,720x957,1080x1435,1280x1700,1440x1913,1927x2560&from=bu&u=vi0JAeAjLNF65j_czfQmd204D0QoA3KuMeG7VDvVCjE&cs=640x0", "https://vk.ru/wall-224120017_133"),
    # Ksagoraris grave care (wall-211382737_595)
    ("vk-ksagoraris-grave-1", "https://sun9-46.vkuserphoto.ru/s/v1/ig2/WxEQiApdYgLihsq4t6QpCmtHsSvqrNEMpGBB5cUpWOrpRCxEDThhYX8pMqm2XRd03U4YzlYvM0MvRYLCr4LPAq83.jpg?quality=95&as=32x43,48x64,72x96,108x144,160x213,240x320,360x480,480x640,540x720,640x853,720x960,960x1280&from=bu&u=YEeaBdzYZY4_Lm7t7ydgDxgZRmLp7zklT1z7wXm5IfM&cs=640x0", "https://vk.ru/wall-211382737_595"),
]

# Also try swapping cs=... to higher size? No, VK signs cs query params in some CDNs, so just fetch exact URLs first!
saved = []
for slug, url, post_url in ITEMS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://vk.ru/"})
        data = urllib.request.urlopen(req, timeout=25).read()
        digest = hashlib.sha256(data).hexdigest()[:8]
        fname = f"{slug}-{digest}.jpg"
        fp = OUT / fname
        fp.write_bytes(data)
        with Image.open(fp) as im:
            w, h = im.size
        saved.append({"slug": slug, "file": f"assets/photos/{fname}", "w": w, "h": h, "bytes": len(data), "post": post_url})
        print(f"OK {fname} ({w}x{h}, {len(data)} B)")
    except Exception as e:
        print(f"ERR {slug}: {e}")

Path("research/vk_r2_final_downloaded.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"TOTAL: {len(saved)}")
