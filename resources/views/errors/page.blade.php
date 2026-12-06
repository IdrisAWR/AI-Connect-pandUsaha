{{-- Self-contained on purpose: must render when Vite, the session or the database is what broke. --}}
@php
    $code = isset($exception) ? $exception->getStatusCode() : 500;
    // Unmatched routes skip the web middleware, so the locale cookie is read here.
    $lang = request()->cookie('locale') === 'jv' ? 'jv' : 'id';
    [$title, $body] = match (true) {
        $code === 401 || $code === 403 => ['Halaman ini tidak bisa kamu buka', 'Akunmu tidak punya izin ke halaman ini.'],
        $code === 404 => ['Halaman ini tidak ditemukan', 'Alamatnya mungkin salah ketik, atau halamannya sudah dipindah.'],
        $code === 419 => ['Halaman sudah terlalu lama terbuka', 'Demi keamanan, muat ulang halaman lalu coba lagi.'],
        $code === 429 => ['Terlalu banyak permintaan', 'Tunggu sebentar, lalu coba lagi.'],
        $code === 503 => ['PandUsaha sedang diperbaiki', 'Coba buka lagi beberapa menit lagi.'],
        $code >= 500 => ['Ada gangguan di sisi kami', 'Bukan salahmu. Coba lagi sebentar lagi.'],
        default => ['Permintaan tidak bisa diproses', 'Kembali ke beranda lalu coba lagi.'],
    };
    $retry = in_array($code, [419, 429]) || $code >= 500;
@endphp
<!DOCTYPE html>
<html lang="{{ $lang }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ __($title, [], $lang) }} - PandUsaha</title>
    <link rel="icon" href="/favicon.ico">
    <script>
        try { if (localStorage.getItem('theme') === 'light') document.documentElement.classList.add('light'); } catch (e) {}
    </script>
    <style>
        :root { color-scheme: dark; --bg: #080d1c; --fg: #f3efe4; --muted: #a7adc2; --line: #323c61; --btn: #fabc30; --btn-fg: #0b1020; --gold: #eaa11b; --fill: #111830; --ring: #fabc30; }
        html.light { color-scheme: light; --bg: #faf7f0; --fg: #141a2b; --muted: #565b6c; --line: #d3c9b1; --btn: #111c3a; --btn-fg: #fddf73; --fill: #fff; --ring: #8a5a0a; }
        * { box-sizing: border-box; margin: 0; }
        body { min-height: 100vh; min-height: 100svh; display: grid; place-items: center; padding: 24px; background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, sans-serif; }
        main { display: grid; grid-template-columns: 240px minmax(0, 400px); gap: 48px; align-items: center; }
        svg { width: 100%; height: auto; }
        .brand { display: flex; align-items: center; gap: 8px; margin-bottom: 32px; font-weight: 600; }
        h1 { font: 600 clamp(28px, 5vw, 40px)/1.2 'Lora Variable', Georgia, serif; text-wrap: balance; }
        p { margin-top: 16px; color: var(--muted); }
        nav { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px; }
        a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 20px; border: 1px solid var(--line); border-radius: 12px; color: var(--fg); font-weight: 600; text-decoration: none; }
        a.primary { background: var(--btn); border-color: var(--btn); color: var(--btn-fg); }
        a:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
        @media (max-width: 720px) {
            main { grid-template-columns: minmax(0, 400px); gap: 32px; justify-items: center; text-align: center; }
            svg { width: 160px; }
            .brand, nav { justify-content: center; }
        }
    </style>
</head>
<body>
    <main>
        {{-- Gunungan: the shadow-puppet figure that marks a change of scene. --}}
        <svg viewBox="0 0 240 320" aria-hidden="true" fill="none" stroke="var(--gold)" stroke-linejoin="round" stroke-linecap="round">
            <path fill="var(--fill)" stroke-width="3" d="M120 8C132 52 168 70 188 104C214 146 232 190 214 232C204 254 186 262 164 266H76C54 262 36 254 26 232C8 190 26 146 52 104C72 70 108 52 120 8Z"/>
            <path stroke-width="1.5" opacity=".5" d="M120 36C132 70 160 86 176 114C198 150 212 188 198 222C188 244 170 250 152 252H88C70 250 52 244 42 222C28 188 42 150 64 114C80 86 108 70 120 36Z"/>
            <path stroke-width="1.5" d="M120 62V112M120 80Q104 78 100 64M120 80Q136 78 140 64M120 100Q96 100 86 84M120 100Q144 100 154 84M120 208V252M104 252V232Q120 214 136 232V252"/>
            <path stroke-width="3" d="M112 266V312M128 266V312M96 312H144"/>
            <text x="120" y="176" text-anchor="middle" fill="var(--fg)" stroke="none" font-family="Georgia, serif" font-size="56" font-weight="600" style="font-variant-numeric:lining-nums">{{ $code }}</text>
        </svg>
        <div>
            <div class="brand"><img src="/logo-mark.png" alt="" width="32" height="32" style="object-fit:contain">PandUsaha</div>
            <h1>{{ __($title, [], $lang) }}</h1>
            <p>{{ __($body, [], $lang) }}</p>
            {{-- target=_top: Inertia shows error responses inside an iframe overlay. --}}
            <nav>
                @if ($retry)
                    <a class="primary" target="_top" href="{{ url()->previous() }}">{{ __('Coba lagi', [], $lang) }}</a>
                @endif
                @if ($code !== 503)
                    <a @class(['primary' => ! $retry]) target="_top" href="/">{{ __('Ke beranda', [], $lang) }}</a>
                @endif
            </nav>
        </div>
    </main>
</body>
</html>
