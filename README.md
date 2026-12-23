
# AndersWik.se

## Development 

### Start Jekyll

```bash
$ vagrant ssh
$ cd /var/www/public_html
$ jekyll serve --host=0.0.0.0 --watch --force_polling
```

Then open http://127.0.0.1:4000/ http://localhost:4000 or http://192.168.56.35:4000 on the host.

### SCSS

```bash
$ sudo apt install ruby-sass
$ sass --watch input.scss output.css
```

```bash
$ sass _sass/_style.scss css/style.css
```

### Build Production

```bash
$ vagrant ssh
$ cd /var/www/public_html
$ JEKYLL_ENV=production jekyll build
```

This uses `url` from `_config.yml` (https://www.anderswik.se). `jekyll serve` overrides it with the local address, so never deploy a `_site` built by `serve`.

### App icons

The PWAs and the Firefox extensions use the icons in `assets/<slug>/images/`
(`icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png`).
A new app has none. Draw your own, or make placeholders from the app's emoji in
the lists:

```bash
$ python3 _scripts/make-icons.py              # every app that has no icons yet
$ python3 _scripts/make-icons.py fia          # only some apps
$ python3 _scripts/make-icons.py --force fia  # draw over the old ones
```

It never draws over icons that are there, unless you add `--force`.

### Game thumbnails

The pictures on the Games page are `assets/images/games/<slug>.webp`, 240 x 180,
and on the Screensavers page `assets/images/screensavers/<slug>.webp`.
To take one again, from the game as it looks now (needs Firefox):

```bash
$ python3 _scripts/make-thumbnail.py fia              # one game
$ python3 _scripts/make-thumbnail.py ludo fia reversi # several games
$ python3 _scripts/make-thumbnail.py tic-tac-toe --moves "document.getElementById('mode').value = 'pvp'; [0, 4, 1, 3, 2].forEach(i => document.querySelectorAll('.square')[i].click())"
```

`--moves` is JavaScript that runs before the screenshot, so the board isn't empty.
`--width 516` keeps more of the card, for a game with text near its edges, like the quiz.

### Progressive Web Apps

The apps in `_data/pwa.yml` can be installed. After changing an app or the list:

```bash
$ python3 _scripts/make-pwa.py            # all apps
$ python3 _scripts/make-pwa.py blackjack  # only some apps
```

### Firefox extensions

The apps in `_data/extensions.yml` are made into browser extensions in `_extensions/` (Jekyll leaves that folder out of the site). After changing an app or the list:

```bash
$ python3 _scripts/make-extension.py         # all apps
$ python3 _scripts/make-extension.py 8-ball  # only some apps
```

Test in Firefox: `about:debugging`, This Firefox, Load Temporary Add-on, pick `_extensions/<slug>/manifest.json`. Upload `_extensions/<slug>.zip` to https://addons.mozilla.org/developers/ and raise `version` in the list for every new upload.
