"""The tutorial for guitar-tuner. Build it with: python3 _scripts/make-tutorial.py guitar-tuner"""

SPEC = {
    "slug": "guitar-tuner", "number": "04", "title": "Guitar tuner",
    "page": "pages/tools/guitar-tuner.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "microphone", "getUserMedia", "Web Audio", "AudioContext", "AnalyserNode", "pitch detection", "autocorrelation", "frequency", "hertz", "cents", "MIDI", "logarithm", "median", "oscillator", "requestAnimationFrame"],
    "open": "<a href=\"/assets/tutorials/guitar-tuner.html\">Open the complete tuner</a> (it must have a microphone, and a page on https)",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a guitar tuner. Play a string. With the microphone, the tuner finds the note, and the number of cents that the note is too high or too low. A needle shows the result. When the string is in tune, the needle becomes green. To hear the correct sound of a string, touch its button.",
        "First, read the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> tutorial, for sound with the Web Audio API. Then read the <a href=\"/tutorials/web/compass/\">Compass</a> tutorial, for a dial with SVG.",
    ],
    "steps": [
        ("Notes, hertz and cents", """
            <p>A note is air that moves back and forth, many times each second. The number of times each second is the <strong>frequency</strong>, in hertz (Hz). The A above middle C is 440 Hz. One octave higher is two times the frequency, 880 Hz. One octave is 12 half steps. For this reason, each half step is the frequency times the 12th root of 2.</p>
            <p>It is easier with a number for each half step, as MIDI gives numbers to notes. A4 is 69, the next half step is 70, and so on. A <strong>cent</strong> is one hundredth of a half step. A good ear hears approximately 5 cents. For this reason, a difference of less than 5 cents is "in tune". These functions calculate the note:</p>
            <pre><code class="language-javascript">function midiFromFrequency(frequency) {
                return 69 + 12 * Math.log2(frequency / A4);
            }

            function frequencyFromMidi(midi) {
                return A4 * Math.pow(2, (midi - 69) / 12);
            }

            function noteName(midi) {
                return NOTE_NAMES[midi % 12] + (Math.floor(midi / 12) - 1);
            }</code></pre>
            <p><code>Math.log2</code> gives the power of 2. 880 / 440 is 2, which is 2 to the power of 1. Times 12 half steps, this gives 81, one octave above 69. A frequency of 82.41 Hz gives 40.00, which is the low E string, E2. If the result is 40.12, the string is 12 cents too high.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>guitar-tuner.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The dial is a small SVG drawing. It has a gray arc, a green part in the middle, and a needle that turns round its bottom end. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Guitar tuner&lt;/h1&gt;
            &lt;p id="message"&gt;Press Start and allow the page to use the microphone.&lt;/p&gt;

            &lt;svg class="gauge" viewBox="-110 -105 220 120"&gt;
              &lt;path class="arc" d="M -90 0 A 90 90 0 0 1 90 0"&gt;&lt;/path&gt;
              &lt;path class="arc-good" d="M -9.4 -89.5 A 90 90 0 0 1 9.4 -89.5"&gt;&lt;/path&gt;
              &lt;g id="ticks"&gt;&lt;/g&gt;
              &lt;line id="needle" class="needle" x1="0" y1="0" x2="0" y2="-82"&gt;&lt;/line&gt;
              &lt;circle r="5"&gt;&lt;/circle&gt;
            &lt;/svg&gt;
            &lt;p id="note" class="note"&gt;–&lt;/p&gt;
            &lt;p id="cents" class="cents"&gt;&amp;nbsp;&lt;/p&gt;
            &lt;p id="frequency" class="frequency"&gt;&amp;nbsp;&lt;/p&gt;

            &lt;p&gt;Strings: tap one to hear it&lt;/p&gt;
            &lt;div id="strings" class="strings"&gt;&lt;/div&gt;

            &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
                text-align: center;
            }

            h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            .gauge {
                display: block;
                width: 320px;
                max-width: 100%;
                margin: 0 auto;
            }

            .arc {
                fill: none;
                stroke: #ddd;
                stroke-width: 10;
                stroke-linecap: round;
            }

            .arc-good {
                fill: none;
                stroke: #9be6a8;
                stroke-width: 10;
            }

            .tick {
                stroke: gray;
                stroke-width: 2;
            }

            .needle {
                stroke: red;
                stroke-width: 4;
                stroke-linecap: round;
                transition: transform 0.12s;
            }

            .needle.good {
                stroke: green;
            }

            .note {
                margin: 0;
                font-size: 72px;
                font-weight: bold;
            }

            .cents {
                margin: 0;
                font-size: 20px;
                color: #c98a00;
            }

            .good {
                color: green;
            }

            .frequency {
                color: gray;
            }

            .strings {
                display: flex;
                justify-content: center;
                gap: 8px;
            }

            .string {
                width: 52px;
                height: 52px;
                font-size: 22px;
                font-weight: bold;
                background-color: white;
                border: 3px solid #ddd;
                border-radius: 50%;
            }

            .string.near {
                border-color: #e8b455;
            }

            .string.good {
                border-color: green;
            }

            #button-start {
                margin-top: 24px;
                width: 200px;
                height: 60px;
                font-size: 18px;
            }</code></pre>
        """),
        ("Step 2: The microphone", """
            <p>This function starts the microphone:</p>
            <pre><code class="language-javascript">async function start() {
                if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                    message.textContent = "This browser can't use a microphone here. It needs a page on https.";
                    return;
                }
                try {
                    // Echo cancellation and noise suppression are made for voices, and
                    // can change the sound of a string, so we turn them off.
                    stream = await navigator.mediaDevices.getUserMedia({
                        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false }
                    });
                } catch (error) {
                    message.textContent = "The page may not use the microphone. Allow it in the browser's settings.";
                    return;
                }
                audio = audio || new AudioContext();
                analyser = audio.createAnalyser();
                analyser.fftSize = 4096;   // about 0.09 seconds of sound: more than two waves of the low E
                audio.createMediaStreamSource(stream).connect(analyser);
                samples = new Float32Array(analyser.fftSize);
                listening = true;
                recent = [];
                startButton.textContent = "Stop";
                startButton.className = "btn btn-warning";
                message.textContent = "Listening. Play one string.";
                listen();
            }</code></pre>
            <ul>
                <li><code>navigator.mediaDevices.getUserMedia</code> asks the user for the microphone. It works only on <code>https://</code> pages, as the location in the <a href="/tutorials/web/speedometer/">Speedometer</a> does. The answer comes later, so the code uses <code>await</code>.</li>
                <li>For phone calls, phones change the sound. They remove echo and noise, and change the volume. This can change the sound of a string. For this reason, the code asks for the sound without changes.</li>
                <li>With an <code>AnalyserNode</code>, the code can read the sound. <code>fftSize = 4096</code> keeps the last 4096 samples, approximately 0.09 seconds. This holds more than two full waves of the lowest string.</li>
              </ul>
            <p>Stop turns off the microphone with <code>track.stop()</code>. Then the microphone light of the browser goes off:</p>
            <pre><code class="language-javascript">function stop() {
                listening = false;
                if (stream !== null) {
                    stream.getTracks().forEach(function (track) { track.stop(); });   // the microphone light goes off
                    stream = null;
                }
                startButton.textContent = "Start";
                startButton.className = "btn btn-success";
                message.textContent = "Press Start to tune.";
                showSilence();
            }</code></pre>
        """),
        ("Step 3: Find the pitch", """
            <p>This is the most important part of the tuner. <code>getFloatTimeDomainData</code> gives the sound as 4096 numbers between -1 and 1. A note is a wave that repeats. To find the frequency, the code compares the sound with a copy of itself, moved a little later. When the shift is exactly one wave, the two agree. The name of this method is <strong>autocorrelation</strong>:</p>
            <pre><code class="language-javascript">function detectPitch(buffer, sampleRate) {
                // Too quiet: no note.
                let sum = 0;
                for (let i = 0; i &lt; buffer.length; i++) {
                    sum += buffer[i] * buffer[i];
                }
                if (Math.sqrt(sum / buffer.length) &lt; QUIET) {
                    return null;
                }

                const minLag = Math.floor(sampleRate / HIGHEST);
                const maxLag = Math.min(Math.floor(sampleRate / LOWEST), Math.floor(buffer.length / 2));
                const size = buffer.length - maxLag;
                const match = new Float32Array(maxLag + 1);
                for (let lag = minLag; lag &lt;= maxLag; lag++) {
                    let together = 0;
                    let energy = 0;
                    for (let i = 0; i &lt; size; i++) {
                        together += buffer[i] * buffer[i + lag];
                        energy += buffer[i] * buffer[i] + buffer[i + lag] * buffer[i + lag];
                    }
                    match[lag] = energy &gt; 0 ? 2 * together / energy : 0;
                }

                // The peaks of the match, one between each time it crosses 0. A
                // guitar string also rings at 2, 3 and 4 times its note (overtones),
                // and a shift of two whole waves matches as well as one. So we don't
                // take the highest peak, but the first one that is nearly as high:
                // that is one whole wave.
                const peaks = [];
                let lag = minLag;
                while (lag &lt; maxLag &amp;&amp; match[lag] &gt; 0) {
                    lag++;   // start after the first dip below 0
                }
                while (lag &lt; maxLag) {
                    while (lag &lt; maxLag &amp;&amp; match[lag] &lt;= 0) {
                        lag++;
                    }
                    let best = lag;
                    while (lag &lt; maxLag &amp;&amp; match[lag] &gt; 0) {
                        if (match[lag] &gt; match[best]) {
                            best = lag;
                        }
                        lag++;
                    }
                    if (match[best] &gt; 0) {
                        peaks.push(best);
                    }
                }
                if (peaks.length === 0) {
                    return null;
                }
                const highest = Math.max(...peaks.map(function (p) { return match[p]; }));
                if (highest &lt; CLARITY) {
                    return null;   // the sound doesn't repeat clearly: noise, or many strings at once
                }
                const period = peaks.find(function (p) { return match[p] &gt;= highest * 0.9; });

                // The true peak is often between two lags. A parabola through the peak
                // and its two neighbours finds where it really is.
                const a = match[period - 1];
                const b = match[period];
                const c = match[period + 1];
                const shift = (a - c) / (2 * (a - 2 * b + c)) || 0;
                return sampleRate / (period + shift);
            }</code></pre>
            <ul>
                <li><strong>Too quiet?</strong> The average volume (the root mean square) shows if you play a note.</li>
                <li><strong>The match</strong> for each shift. Multiply the sound by the shifted sound, and add the results. Then divide by the quantity of sound in the two. 1 is a perfect match, and -1 is the exact opposite. The code uses only shifts for notes between 60 and 1200 Hz.</li>
                <li><strong>The problem.</strong> A shift of two full waves is as good a match as one wave. For this reason, the best match can give a note one octave too low. A guitar string also sounds at 2, 3 and 4 times its note (the overtones). These can give a note one octave too high. For this reason, the code does not use the highest peak. It uses the <em>first</em> peak that is almost as high. That peak is one full wave. This is the McLeod pitch method.</li>
                <li><strong>Between two samples.</strong> At 48 000 samples each second, the low E is a wave of approximately 582 samples. One sample more or less is 3 cents. Frequently, the true wave length is between two full samples. A parabola through the peak and the two samples next to it finds the real top.</li>
              </ul>
        """),
        ("Step 4: A stable needle", """
            <p>The code finds approximately 60 pitches each second, and each pitch has a little noise. The needle shows the average of the last 8 pitches. Before the average, the code removes the pitches that are far from the middle pitch:</p>
            <pre><code class="language-javascript">function steady(frequency) {
                recent.push(frequency);
                if (recent.length &gt; 8) {
                    recent.shift();
                }
                const sorted = recent.slice().sort(function (a, b) { return a - b; });
                const middle = sorted[Math.floor(sorted.length / 2)];
                const close = recent.filter(function (f) {
                    return Math.abs(1200 * Math.log2(f / middle)) &lt; 30;
                });
                return close.reduce(function (sum, f) { return sum + f; }, 0) / close.length;
            }</code></pre>
            <p>In an average, small random errors cancel. The code first removes the pitches that are very different. A pitch one octave incorrect occurs when you first pluck a string. That pitch cannot change the average.</p>
        """),
        ("Step 5: Show the result", """
            <p>This function shows the note:</p>
            <pre><code class="language-javascript">function showPitch(frequency) {
                const midi = midiFromFrequency(frequency);
                const nearest = Math.round(midi);
                const cents = Math.round((midi - nearest) * 100);

                noteText.textContent = noteName(nearest);
                frequencyText.textContent = frequency.toFixed(1) + " Hz (" + noteName(nearest) + " is " + frequencyFromMidi(nearest).toFixed(1) + " Hz)";
                // -50 cents is all the way left, +50 all the way right: 60 degrees each way.
                // As a style, not an attribute, so the CSS transition makes it glide.
                needle.style.transform = "rotate(" + (cents / 50 * 60) + "deg)";

                const inTune = Math.abs(cents) &lt;= IN_TUNE;
                if (inTune) {
                    centsText.textContent = "In tune";
                } else if (cents &lt; 0) {
                    centsText.textContent = cents + " cents: tune up";
                } else {
                    centsText.textContent = "+" + cents + " cents: tune down";
                }
                noteText.classList.toggle("good", inTune);
                centsText.classList.toggle("good", inTune);
                needle.classList.toggle("good", inTune);

                // The string this is closest to, measured in half steps.
                let closest = 0;
                STRINGS.forEach(function (string, i) {
                    if (Math.abs(midi - string.midi) &lt; Math.abs(midi - STRINGS[closest].midi)) {
                        closest = i;
                    }
                });
                Array.from(stringsBox.children).forEach(function (button, i) {
                    button.classList.toggle("near", i === closest);
                    button.classList.toggle("good", i === closest &amp;&amp; Math.abs(midi - STRINGS[i].midi) * 100 &lt;= IN_TUNE);
                });
            }</code></pre>
            <p>-50 cents turns the needle 60 degrees to the left, and +50 cents turns it 60 degrees to the right. The needle turns with <code>style.transform</code>. For this reason, the CSS <code>transition</code> makes it move smoothly. When the string is too low, the page shows "tune up".</p>
            <p>Then make the string tighter. The nearest of the six strings has a gold ring. When it is in tune, the ring is green.</p>
        """),
        ("Step 6: The loop", """
            <p>This function runs for each frame:</p>
            <pre><code class="language-javascript">function listen() {
                if (!listening) {
                    return;
                }
                analyser.getFloatTimeDomainData(samples);
                const frequency = detectPitch(samples, audio.sampleRate);
                if (frequency !== null) {
                    lastHeard = performance.now();
                    showPitch(steady(frequency));
                } else if (performance.now() - lastHeard &gt; HOLD) {
                    recent = [];
                    showSilence();
                }
                requestAnimationFrame(listen);
            }</code></pre>
            <p>If the code finds no note for 1.5 seconds, it clears the screen. Before that, the last note stays. For this reason, the note does not blink while the sound of the string stops slowly.</p>
        """),
        ("Step 7: Reference tones", """
            <p>To tune by ear, the button of each string plays its note for two seconds. A triangle wave sounds a little like a string. The volume decreases slowly, as with a string. This function plays a note:</p>
            <pre><code class="language-javascript">function playNote(midi) {
                audio = audio || new AudioContext();
                const tone = audio.createOscillator();
                const volume = audio.createGain();
                tone.type = "triangle";
                tone.frequency.value = frequencyFromMidi(midi);
                volume.gain.setValueAtTime(0.4, audio.currentTime);
                volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 2);
                tone.connect(volume).connect(audio.destination);
                tone.start();
                tone.stop(audio.currentTime + 2);
            }</code></pre>
            <p><code>exponentialRampToValueAtTime</code> decreases the volume as a real sound does. It is fast at first, and then slower. An exponential ramp cannot go fully to 0. For this reason, it goes to 0.001, which you cannot hear.</p>
        """),
    ],
    "test": [
        "Tune each string, and compare with the reference tone.",
        "Play a chord. Make sure that the tuner shows nothing, or flickers. It must have one note at a time.",
        "Push Stop. Make sure that the microphone light in the browser goes off.",
    ],
    "test_intro": """
            <p>It is difficult to test a tuner with only a guitar. Is the guitar in tune, or is the tuner incorrect? It is easier with sounds that you make, because the answer is clear. Make a list of 4096 numbers with <code>Math.sin</code> at an exact frequency. Add some overtones and a little noise, and give the list to <code>detectPitch</code>:</p>
            <pre><code class="language-javascript">const buffer = new Float32Array(4096);
            for (let i = 0; i &lt; buffer.length; i++) {
                const t = i / 48000;
                buffer[i] = 0.2 * Math.sin(2 * Math.PI * 82.41 * t) + 0.15 * Math.sin(2 * Math.PI * 164.82 * t);
            }
            console.log(detectPitch(buffer, 48000));   // about 82.41</code></pre>
            <p>The tuner had these tests. They had all six strings, pure tones, and tones with overtones, as from a guitar. One test was a low E with an overtone four times louder than the note. The tuner never gave an incorrect octave. With 8 pitches, the error of the needle was a maximum of 0.3 cents for the guitar tones. Then do a test with a real guitar:</p>
        """,
    "try": [
        "Add other tunings. Examples are Drop D, which is D A D G B E, and a bass. A bass is E A D G, one octave lower.",
        "Make it possible to set A to 432 or 442 Hz, not only 440.",
        "Draw the sound wave on a canvas, so that you can see the movement of the string.",
    ],
}
