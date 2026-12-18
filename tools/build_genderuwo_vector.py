#!/usr/bin/env python3
"""Bangun karakter Genderuwo versi vektor lewat MCP VectorCraft (headless).

Menghasilkan:
  art/genderuwo/genderuwo_karakter.vectorcraft  (native, berlayer)
  art/genderuwo/genderuwo_karakter.svg
  art/genderuwo/genderuwo_karakter.png
"""
import json
import os
import re
import subprocess
from argparse import ArgumentParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "art", "genderuwo")


class MCP:
    def __init__(self):
        self.p = subprocess.Popen(
            ["vectorcraft-cli", "mcp", "--headless"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        self.id = 0
        self.request("initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "genderuwo-vector", "version": "1.0"},
        })
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

    def send(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n")
        self.p.stdin.flush()

    def request(self, method, params):
        self.id += 1
        rid = self.id
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("server closed: " + self.p.stderr.read()[-2000:])
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == rid and ("result" in msg or "error" in msg):
                if "error" in msg:
                    raise RuntimeError(json.dumps(msg["error"]))
                return msg["result"]

    def call(self, tool, args=None):
        res = self.request("tools/call", {"name": tool, "arguments": args or {}})
        text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        if res.get("isError"):
            raise RuntimeError(f"{tool}: {text}")
        return text

    def call_json(self, tool, args=None):
        t = self.call(tool, args)
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            return t


# Ungu kecokelatan mengikuti sprite, dengan kuningan dan ambar sebagai aksen.
INK = "#272032"
FUR = "#614b61"
FUR_D = "#49394f"
FUR_L = "#826880"
FUR_GLOW = "#a58796"
MUZZLE = "#ad8b96"
MUZZLE_D = "#8c687f"
IVORY = "#f9e7bc"
IVORY_D = "#c29b71"
EYE = "#ffbf49"
EYE_L = "#ffe796"
BROWN = "#613e38"
CLOTH = "#945c3d"
GOLD = "#dca865"
GOLD_L = "#f7d495"
CX = 256


def mirror(d):
    """Cerminkan path absolut terhadap sumbu tengah kanvas."""
    is_x = True
    reflected = []
    for token in re.findall(r"[MLCZ]|-?\d+(?:\.\d+)?", d):
        if token.isalpha():
            is_x = True
            reflected.append(token)
        else:
            reflected.append(f"{2 * CX - float(token):g}" if is_x else token)
            is_x = not is_x
    return " ".join(reflected)


def path(d, name, fill, stroke=INK, width=6):
    params = {
        "d": d, "name": name, "fill": fill or "none",
        "stroke": stroke or "none", "join": "round", "cap": "round",
    }
    if stroke:
        params["strokeWidth"] = width
    return {"id": "draw_path", "params": params}


def pair(d, name, fill, stroke=INK, width=6):
    return [
        path(d, f"{name} Kiri", fill, stroke, width),
        path(mirror(d), f"{name} Kanan", fill, stroke, width),
    ]


def ellipse(cx, cy, width, height, name, fill):
    return {"id": "draw_shape", "params": {
        "shape": "ellipse", "x": cx - width / 2, "y": cy - height / 2,
        "width": width, "height": height, "name": name, "fill": fill, "stroke": "none",
    }}


# Lapisan 1. Telapak lebar, lengan besar, dan jambul yang menyatu dengan kepala.
body = pair(
    "M 153 401 C 163 385 209 388 228 410 C 238 422 235 439 231 449 "
    "C 248 465 233 486 211 484 L 161 484 C 139 483 130 473 136 457 "
    "C 138 451 144 447 150 443 C 146 429 146 414 153 401 Z",
    "Kaki", FUR_D,
)
body += pair(
    "M 143 461 C 152 449 176 447 193 451 C 207 453 219 459 226 470 "
    "C 201 463 175 478 143 470 Z",
    "Cahaya Telapak", FUR_L, None,
)
for i, claw in enumerate([
    "M 147 467 C 148 458 163 454 168 463 C 170 469 163 477 154 481 C 149 478 146 473 147 467 Z",
    "M 172 467 C 174 458 190 457 192 467 C 193 475 185 482 179 484 C 173 480 171 473 172 467 Z",
    "M 198 468 C 201 460 215 460 217 468 C 216 475 211 480 203 483 C 199 479 197 473 198 468 Z",
], 1):
    body += pair(claw, f"Cakar Kaki {i}", "#ddc393", INK, 3.5)

body.append(path(
    "M 256 216 C 187 216 143 250 126 309 C 104 378 144 427 199 434 "
    "C 235 440 278 445 315 433 C 375 417 405 372 384 308 "
    "C 366 249 324 217 256 216 Z",
    "Badan", FUR,
))
body.append(path(
    "M 159 351 C 159 317 201 291 255 294 C 308 292 346 320 353 355 "
    "C 330 383 294 402 252 401 C 205 405 171 388 159 351 Z",
    "Bulu Dada", FUR_L, None,
))
body.append(path(
    "M 188 307 C 198 341 224 355 254 361 L 249 350 "
    "C 267 354 295 350 309 336 C 291 338 272 330 261 311 Z",
    "Bulu Di Bawah Dagu", FUR_D, None,
))

# Surai menutupi sambungan bahu.
arm = (
    "M 150 252 C 116 253 92 270 84 301 L 78 297 L 79 314 "
    "C 60 332 57 353 68 379 L 62 377 L 70 394 "
    "C 67 420 84 440 109 442 C 128 445 149 435 154 418 "
    "C 162 418 168 414 170 406 C 174 396 165 389 158 388 "
    "C 167 371 165 356 161 339 L 174 345 L 170 324 "
    "C 186 306 186 264 150 252 Z"
)
body += pair(arm, "Lengan", FUR)
body += pair(
    "M 147 296 C 162 305 160 325 148 342 C 157 366 149 381 139 395 "
    "C 147 402 150 413 143 425 C 154 423 158 419 161 413 "
    "C 172 414 173 395 158 388 C 167 370 165 352 160 338 "
    "L 169 341 L 165 324 C 173 313 179 300 174 290 Z",
    "Bayangan Lengan", FUR_D, None,
)
body += [
    path(
        "M 92 317 C 99 285 121 269 147 266 C 151 276 147 287 134 292 "
        "C 127 294 113 300 108 305 L 112 309 L 99 312 L 101 316 Z",
        "Cahaya Bahu Kiri", FUR_L, None,
    ),
    path(
        "M 128 327 C 111 335 97 352 93 372 L 102 367 L 99 378 "
        "C 117 373 133 348 128 327 Z",
        "Cahaya Lengan Kiri", FUR_L, None,
    ),
    path(
        "M 389 278 C 400 283 412 293 416 304 C 404 301 394 296 388 289 Z",
        "Cahaya Bahu Kanan", FUR_L, None,
    ),
]
body += pair(
    "M 88 396 C 85 408 89 419 96 425 M 108 403 C 106 414 111 424 117 428",
    "Lipatan Jari", None, FUR_D, 4,
)
for i, claw in enumerate([
    "M 76 419 C 78 413 88 414 93 420 C 96 429 89 439 80 445 C 77 438 75 428 76 419 Z",
    "M 97 429 C 101 423 111 425 114 431 C 116 441 108 452 101 456 C 97 449 95 438 97 429 Z",
    "M 118 429 C 122 422 133 420 137 427 C 140 436 132 446 124 451 C 120 445 117 437 118 429 Z",
    "M 135 393 C 141 390 149 393 150 400 C 151 407 141 414 135 414 C 133 407 132 399 135 393 Z",
], 1):
    body += pair(claw, f"Cakar Tangan {i}", IVORY, INK, 3.5)

body += pair(
    "M 165 155 C 143 142 112 132 80 137 C 94 151 100 176 126 184 "
    "C 140 189 151 187 163 182 Z",
    "Kuping", FUR,
)
body += pair(
    "M 94 144 C 111 146 135 152 151 164 L 145 177 C 121 178 106 160 94 144 Z",
    "Dalam Kuping", MUZZLE_D, None,
)
horn = (
    "M 190 144 C 160 141 138 118 129 91 C 123 73 125 51 135 33 "
    "C 141 63 159 82 179 93 C 191 100 206 107 211 119 "
    "C 207 129 201 138 190 144 Z"
)
body += pair(horn, "Tanduk", IVORY, INK, 6)
body += pair(
    "M 132 63 C 138 93 158 111 180 119 C 187 121 198 120 206 118 "
    "C 202 128 197 134 188 140 C 156 134 131 101 132 63 Z",
    "Bayangan Tanduk", IVORY_D, None,
)
body += pair(
    "M 138 88 C 143 87 148 84 150 81 M 150 108 C 155 107 161 103 163 99 "
    "M 168 123 C 175 122 181 117 184 112",
    "Gurat Tanduk", None, "#aa825f", 3.5,
)
body.append(path(
    "M 138 170 C 146 141 169 122 204 117 C 217 115 228 116 238 118 "
    "C 236 106 229 95 217 89 C 240 86 257 96 264 110 "
    "C 266 99 276 91 288 88 C 282 102 284 110 288 118 "
    "C 299 111 312 109 327 113 L 320 123 C 346 131 365 148 372 171 "
    "C 378 189 380 204 379 220 L 397 239 L 381 240 L 394 262 "
    "L 374 259 L 375 279 L 355 274 L 352 292 L 335 286 "
    "C 316 309 286 323 257 324 C 225 323 199 309 179 295 "
    "L 159 300 L 162 284 L 139 289 L 144 271 L 122 276 L 134 257 "
    "L 114 256 L 132 236 L 115 233 C 130 218 128 194 138 170 Z",
    "Kepala dan Jambul", FUR, INK, 7,
))
body.append(path(
    "M 257 321 C 225 320 194 303 180 290 L 164 296 L 166 280 "
    "L 143 285 L 148 266 L 130 270 L 143 251 L 124 253 "
    "C 145 234 145 197 160 189 C 164 219 175 246 197 258 "
    "C 231 282 296 287 330 253 C 346 240 363 223 371 198 "
    "C 372 210 375 218 375 222 L 391 237 L 375 237 L 388 258 "
    "L 370 254 L 372 275 L 353 269 L 348 286 L 333 281 "
    "C 315 304 280 320 257 321 Z",
    "Bayangan Surai", FUR_D, None,
))
body.append(path(
    "M 151 173 C 162 146 190 132 223 131 C 238 131 253 138 263 146 "
    "C 248 142 231 143 218 146 L 224 153 C 202 151 180 160 169 171 "
    "L 173 176 L 160 176 L 152 185 Z",
    "Cahaya Dahi", FUR_L, None,
))
body.append(path(
    "M 240 104 C 248 108 255 114 259 123 L 252 119 L 253 128 "
    "C 247 121 245 112 240 104 Z",
    "Cahaya Jambul", FUR_GLOW, None,
))
body += pair(
    "M 151 204 C 147 220 150 232 145 240 M 162 253 C 166 259 171 265 179 269",
    "Garis Surai", None, FUR_L, 4,
)

# Lapisan 2. Mata ambar, moncong, dan dua taring besar.
face = pair(
    "M 167 184 C 191 171 219 174 242 194 C 243 222 224 237 203 235 "
    "C 181 232 167 215 167 184 Z",
    "Rongga Mata", INK, None,
)
face += pair(
    "M 177 193 C 192 185 215 187 232 199 C 230 216 220 227 205 227 "
    "C 189 226 178 212 177 193 Z",
    "Mata Ambar", EYE, None,
)
face += pair(
    "M 180 200 C 194 206 212 207 228 204 C 224 218 216 224 205 224 "
    "C 193 223 183 214 180 200 Z",
    "Cahaya Ambar", EYE_L, None,
)
for x, side in [(209, "Kiri"), (303, "Kanan")]:
    face += [
        ellipse(x, 205, 15, 25, f"Pupil {side}", INK),
        ellipse(x - 4, 199, 7, 7, f"Kilau Mata {side}", "#fff9dd"),
    ]
face += pair(
    "M 160 182 C 176 166 203 164 225 173 C 236 178 246 184 252 194 "
    "C 243 201 232 202 224 197 C 203 186 181 184 165 192 Z",
    "Alis", "#3b2c42", INK, 4.5,
)
face += pair(
    "M 170 179 C 184 171 203 171 218 177",
    "Aksen Alis", None, FUR_L, 3,
)
face.append(path(
    "M 256 218 C 231 206 200 220 185 242 C 174 259 185 281 203 291 "
    "C 217 301 239 302 256 301 C 277 303 301 296 313 286 "
    "C 330 272 334 252 321 238 C 304 218 279 207 256 218 Z",
    "Moncong", MUZZLE, INK, 5.5,
))
face.append(path(
    "M 185 253 C 203 262 226 263 256 260 C 289 261 313 259 327 250 "
    "C 331 271 309 299 269 298 C 233 301 188 294 185 264 Z",
    "Bayangan Moncong", MUZZLE_D, None,
))
face += pair(
    "M 187 240 C 193 229 211 228 220 236 C 213 243 202 248 190 246 Z",
    "Rona Pipi", "#d38c93", None,
)
face.append(path(
    "M 203 264 C 217 274 240 274 255 267 C 265 271 285 274 309 263 "
    "C 304 281 283 292 256 292 C 231 292 210 283 203 264 Z",
    "Mulut", INK, INK, 4,
))
face.append(path(
    "M 225 282 C 242 278 263 278 285 283 C 269 292 241 293 225 282 Z",
    "Bibir Bawah", "#9e5e72", None,
))
face += pair(
    "M 206 277 C 202 267 207 254 219 244 C 216 257 222 267 231 276 "
    "C 224 284 213 286 206 277 Z",
    "Taring", IVORY, INK, 4.5,
)
face += pair(
    "M 209 273 C 214 278 219 277 224 273 L 228 276 C 223 281 216 282 211 279 Z",
    "Bayangan Taring", IVORY_D, None,
)
face.append(path(
    "M 233 237 C 237 228 249 227 256 230 C 264 227 278 230 280 237 "
    "C 281 246 267 255 256 255 C 245 255 231 246 233 237 Z",
    "Hidung", "#584256", INK, 4,
))
face.append(path("M 240 238 C 246 234 251 235 254 237", "Kilau Hidung", None, FUR_GLOW, 4))
face.append(path("M 256 255 L 256 265", "Garis Moncong", None, INK, 4))

# Lapisan 3. Lipatan dan motif kain dikelompokkan di sekitar panel depan.
skirt = [
    path(
        "M 155 355 C 192 346 216 351 249 360 C 284 350 317 346 356 354 "
        "C 350 375 357 404 358 429 C 340 441 327 440 314 437 L 300 452 "
        "C 280 447 262 437 249 440 C 231 445 215 450 197 445 "
        "L 183 436 C 169 435 156 431 147 422 C 156 398 157 375 155 355 Z",
        "Kain Batik", CLOTH,
    ),
    path(
        "M 150 414 C 170 418 184 413 197 408 L 191 438 L 182 432 "
        "C 168 432 157 426 150 420 Z",
        "Lipatan Kain Kiri", BROWN, None,
    ),
    path(
        "M 355 425 C 342 436 324 437 314 433 L 310 440 L 300 447 "
        "C 286 444 277 439 267 437 C 291 430 304 414 312 390 "
        "C 324 404 338 415 355 417 Z",
        "Lipatan Kain Kanan", BROWN, None,
    ),
    path(
        "M 156 418 C 172 424 184 418 197 415 M 308 425 C 323 431 342 428 351 421",
        "Lis Tepi Kain", None, GOLD, 4,
    ),
]
for i, (x, y) in enumerate([(176, 390), (200, 404), (312, 400), (336, 388)], 1):
    motif = (
        f"M {x} {y} C {x-9} {y-1} {x-11} {y-7} {x-9} {y-10} "
        f"C {x-4} {y-12} {x-1} {y-6} {x} {y} "
        f"C {x+1} {y-6} {x+4} {y-12} {x+9} {y-10} "
        f"C {x+11} {y-7} {x+9} {y-1} {x} {y} "
        f"C {x+9} {y+1} {x+11} {y+7} {x+9} {y+10} "
        f"C {x+4} {y+12} {x+1} {y+6} {x} {y} "
        f"C {x-1} {y+6} {x-4} {y+12} {x-9} {y+10} "
        f"C {x-11} {y+7} {x-9} {y+1} {x} {y} Z"
    )
    skirt.append(path(motif, f"Motif Kawung {i}", None, GOLD, 2.5))
skirt += [
    path(
        "M 151 352 C 181 345 214 347 245 355 C 284 353 318 344 359 350 "
        "L 358 371 C 319 369 284 377 247 378 C 212 373 184 367 152 375 Z",
        "Ikat Pinggang", BROWN, INK, 5.5,
    ),
    path(
        "M 157 359 C 192 353 224 359 246 363 C 287 362 323 351 353 356",
        "Sulam Ikat Pinggang", None, GOLD, 4.5,
    ),
    path(
        "M 219 374 C 241 366 273 364 294 369 C 284 397 291 432 278 448 "
        "L 257 461 L 222 448 C 228 420 213 399 219 374 Z",
        "Panel Depan", GOLD, INK, 5.5,
    ),
    path(
        "M 283 374 C 280 398 284 428 274 443 L 256 454 L 228 444 "
        "C 248 445 264 428 267 412 C 268 401 266 386 270 376 Z",
        "Bayangan Panel", "#bd8551", None,
    ),
    path("M 256 387 L 274 409 L 253 431 L 234 410 Z", "Ketupat Luar", BROWN, None),
    path("M 255 394 L 267 409 L 253 423 L 241 410 Z", "Ketupat Dalam", GOLD_L, None),
    path("M 254 402 L 260 409 L 253 415 L 248 410 Z", "Pusat Ketupat", BROWN, None),
    path("M 233 437 L 256 447 L 274 435", "Sulam Panel", None, GOLD_L, 4),
    path(
        "M 224 371 C 241 364 247 358 252 355 C 265 349 279 354 281 364 "
        "C 283 371 271 380 250 381 C 240 381 230 376 224 371 Z",
        "Simpul Kain", GOLD, INK, 4.5,
    ),
    path("M 249 373 C 259 373 269 369 270 363", "Lipatan Simpul", None, BROWN, 3.5),
]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default=OUT_DIR)
    args = parser.parse_args()
    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    c = MCP()
    c.call("command_run", {"id": "file.new", "params": {
        "name": "Genderuwo", "width": 512, "height": 512, "units": "Pixels",
    }})

    layers = [
        ("1 Bulu & Tubuh", body),
        ("2 Wajah", face),
        ("3 Kain Batik", skirt),
    ]
    for i, (name, steps) in enumerate(layers):
        layer_command = "layer.setProps" if i == 0 else "layer.new"
        c.call("command_run", {"id": layer_command, "params": {"name": name}})
        c.call("command_batch", {"atomic": True, "label": name, "steps": steps})

    doc = c.call_json("doc_inspect")
    actual = {layer["name"]: len(layer["children"]) for layer in doc["layers"]}
    expected = {name: len(steps) for name, steps in layers}
    if actual != expected:
        raise RuntimeError(f"Layer VectorCraft tidak lengkap: {actual}, seharusnya {expected}")

    for tool, extension in [("save_file", "vectorcraft"), ("export", "svg"), ("export", "png")]:
        output = os.path.join(output_dir, f"genderuwo_karakter.{extension}")
        result = c.call_json(tool, {"path": output})
        print(f"{result['path']} ({result['bytes']} byte)")
        for warning in result.get("warnings", []):
            print(warning)


if __name__ == "__main__":
    main()
