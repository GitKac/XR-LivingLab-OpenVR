# -*- coding: utf-8 -*-
# Copyright (c) 2026 GitKac
# Based on template/main.py from XR Living Lab IP PAN (XR-LivingLab-OpenVR)
# Modified: 2026-12-18 (bright gallery scene, procedural artwork,
#           MBCT decentering stages, world-space plaque, event markers)
# SPDX-License-Identifier: GPL-3.0-only
# Project: Nieruchoma forma, zmienne oceny / Unchanging Form, Changing Judgments
"""XR Living Lab - Nieruchoma forma, zmienne oceny (Vizard 8.3.1 / Windows).

Koncepcja: Jasna galeria sztuki (pomysly_na_srodowiska.md, nr 2) +
           "Dzielo pozostaje, oceny sie zmieniaja"
           (katalog_cwiczen_psychologicznych.md, nr 6, MBCT/ACT).

Bez zewnetrznych modeli, tekstur, dzwiekow i sprzetu BIOPAC (tryb OFF).
Uruchom F5 w edytorze WorldViz Vizard 8.3.1 (nie w zwyklym Pythonie).

Sterowanie / Controls:
- ENTER / A          : START sesji (300 s) / start session
- SPACE / Trigger    : tryb spoczynkowy = marker TEST; w sesji = kolejny widok
- 1 / 2 / 3          : podglad opinii 1 / 2 / 3 (tryb reczny)
- 0                  : ukryj opinie (samo dzielo / art only)
- T                  : marker TEST (kod 3)
- P                  : pauza / wznowienie licznika sesji
- H                  : pokaz / ukryj tablice tekstowa i podpowiedzi
- E / B              : END sesji (kod 2)
- R                  : ABORT (jesli trwa) + RESET
- HOME               : przywroc widok kamery (desktop)
- Strzalki / Arrows  : rozgladanie sie (desktop, bez wymuszonego ruchu)
- ESC                : bezpieczne przerwanie i wyjscie

Prototyp badawczo-dydaktyczny, nie zwalidowana interwencja kliniczna.
"""
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import time
from collections import deque

import viz
import vizact
import vizinput
import vizshape


def start_display():
    choice = vizinput.choose(
        'Display mode / Tryb wyswietlania',
        ['Desktop / Monitor', 'VR / Gogle (OpenXR)'],
    )
    viz.setMultiSample(4)
    viz.setOption('viz.default_key.quit', 0)
    viz.go()
    hmd = None
    if choice == 1:
        try:
            import openxr
            openxr.config.AssignDefaultInputActions = True
            client = openxr.getClient()
            if client is None:
                raise RuntimeError('No OpenXR runtime / Brak runtime OpenXR')
            for space in (
                openxr.REFERENCE_SPACE_STAGE,
                openxr.REFERENCE_SPACE_LOCAL_FLOOR,
            ):
                if client.isReferenceSpaceSupported(space):
                    client.setReferenceSpace(space)
                    break
            else:
                raise RuntimeError(
                    'Floor tracking unavailable / Brak sledzenia podlogi'
                )
            hmd = openxr.HMD(window=viz.MainWindow)
            head = hmd.getSensor()
            if head is None:
                raise RuntimeError('No head sensor / Brak sensora glowy')
            hmd.setMonoMirror(True)
            viz.mouse.setOverride(viz.ON)
            link = viz.link(head, viz.MainView)
            print('VR / Gogle: OpenXR')
            return ('VR', openxr, client, hmd, link)
        except Exception as exc:
            if hmd is not None:
                try:
                    hmd.remove()
                except Exception:
                    pass
            print('VR failed; desktop fallback / Blad VR; tryb desktop:', exc)
    viz.mouse.setOverride(viz.ON)
    viz.MainView.setPosition([0, EYE_HEIGHT, 0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)


class ControllerButtons(object):
    # Rising edges only; ignore held buttons on focus regain.
    # Tylko nowe nacisniecia; ignoruj przytrzymanie po odzyskaniu fokusu.
    def __init__(self, display, bindings):
        self.mode, self.xr, self.client, self.hmd, self.link = display
        self.bindings = bindings
        self.previous = None
        self.warned = False

    def update(self):
        if self.mode != 'VR':
            return
        try:
            if self.client.getSessionState() != self.xr.SESSION_STATE_FOCUSED:
                self.previous = None
                return
            right = self.xr.getRightHand()
            if right is None:
                self.previous = None
                return
            current = [
                bool(right.getInputState(getattr(self.xr, name)))
                for name, callback in self.bindings
            ]
        except Exception as exc:
            self.previous = None
            if not self.warned:
                print(
                    'Controller unavailable; use keyboard / '
                    'Kontroler niedostepny; uzyj klawiatury:',
                    exc,
                )
                self.warned = True
            return
        previous = self.previous
        self.previous = current
        if previous is not None:
            for i, pressed in enumerate(current):
                if pressed and not previous[i]:
                    self.bindings[i][1]()


# Configuration / Konfiguracja
MARKER_MODE = 'OFF'       # 'OFF', 'TTL', 'NDT'
TTL_PORT = None           # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2   # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05    # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300.0   # 5 minut (do testow Free mozna czasowo skrocic)
EYE_HEIGHT = 1.55

# Stage schedule in seconds / Harmonogram etapow sesji (w sekundach)
STAGE_INTRO_END = 30.0
STAGE_OPINION_1_END = 90.0
STAGE_OPINION_2_END = 150.0
STAGE_OPINION_3_END = 210.0
STAGE_ART_ONLY_END = 270.0
ART_ONLY_PROMPT_SECONDS = 12.0  # po tym czasie tablica gasnie calkowicie

display = start_display()
mode = display[0]
# Desktop: arrows rotate view. VR: physical head tracking, no artificial motion.
# Desktop: strzalki obracaja widok. VR: sledzenie glowy, bez sztucznego ruchu.
yaw = 0.0
pitch = 0.0


def look():
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(max(viz.getFrameElapsed(), 0.0), 0.1)
    yaw += 45.0 * dt * (
        int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT))
    )
    pitch += 32.0 * dt * (
        int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP))
    )
    yaw = max(-85.0, min(85.0, yaw))
    pitch = max(-45.0, min(55.0, pitch))
    viz.MainView.setEuler([yaw, pitch, 0])


def home():
    global yaw, pitch
    if mode == 'DESKTOP':
        yaw = 0.0
        pitch = 0.0
        viz.MainView.setPosition([0, EYE_HEIGHT, 0])
        viz.MainView.setEuler([0, 0, 0])


# ----- YOUR SCENE / TWOJA SCENA: JASNA GALERIA SZTUKI -----
def add_box(size, pos, color, unlit=False, euler=None):
    node = vizshape.addBox(size=size)
    node.setPosition(pos)
    node.color(color)
    if euler is not None:
        node.setEuler(euler)
    if unlit:
        node.disable(viz.LIGHTING)
    return node


def build_gallery():
    # Cieple, jasne tlo i spokojna przestrzen wystawiennicza
    viz.clearcolor(0.88, 0.87, 0.84)

    # Podloga (poziom stop y = 0.0)
    add_box([12.0, 0.10, 12.0], [0.0, -0.05, 2.2], (0.76, 0.72, 0.65))
    # Subtelna listwa podlogowa pod glowna sciana
    add_box([11.8, 0.12, 0.06], [0.0, 0.06, 5.07], (0.62, 0.58, 0.52))

    # Sciany galerii
    wall_color = (0.93, 0.92, 0.89)
    add_box([12.0, 4.2, 0.20], [0.0, 2.1, 5.20], wall_color)    # glowna
    add_box([0.20, 4.2, 12.0], [-5.90, 2.1, 2.2], wall_color)   # lewa
    add_box([0.20, 4.2, 12.0], [5.90, 2.1, 2.2], wall_color)    # prawa
    add_box([12.0, 4.2, 0.20], [0.0, 2.1, -3.70], wall_color)   # tylna

    # Sufit i swietlik (wrazenie naturalnego swiatla dziennego)
    add_box([12.0, 0.15, 12.0], [0.0, 4.25, 2.2], (0.95, 0.95, 0.93))
    add_box([5.2, 0.04, 1.4], [0.0, 4.16, 3.0], (0.99, 0.98, 0.94), unlit=True)

    # Boczne minimalistyczne postumenty z prostymi formami (orientacja przestrzeni)
    for side in (-1.0, 1.0):
        px = side * 3.85
        add_box([0.62, 0.92, 0.62], [px, 0.46, 4.15], (0.87, 0.85, 0.81))
        orb = vizshape.addSphere(radius=0.17, slices=24, stacks=16)
        orb.setPosition([px, 1.09, 4.15])
        orb.color((0.55, 0.59, 0.61) if side < 0 else (0.72, 0.63, 0.52))

    # Minimalistyczna lawka po bokach (za/z boku, bez zaslaniania widoku)
    add_box([1.8, 0.08, 0.52], [-3.4, 0.42, 1.1], (0.68, 0.60, 0.49))
    add_box([0.12, 0.38, 0.44], [-4.15, 0.19, 1.1], (0.45, 0.43, 0.41))
    add_box([0.12, 0.38, 0.44], [-2.65, 0.19, 1.1], (0.45, 0.43, 0.41))

    # ---- Centralne, niezmienne, wieloznaczne dzielo sztuki ----
    # Rama obrazu zamontowana na scianie z = 5.10
    art_y = 2.28
    art_z = 5.04
    frame_color = (0.28, 0.24, 0.20)
    add_box([2.96, 1.82, 0.06], [0.0, art_y, art_z - 0.02], frame_color)
    # Jasne tlo plotna (bez oswietlenia -> stale, neutralne kolory)
    add_box([2.72, 1.58, 0.04], [0.0, art_y, art_z - 0.045], (0.94, 0.92, 0.87), unlit=True)

    # Warstwy geometryczne: rownowaga chlodnego blekitu/szarosci i cieplej ochry
    # oraz otwartej przerwy (celowa wieloznacznosc interpretacyjna)
    # 1. Lewy chlodny blok (stabilnosc / dystans)
    add_box([1.05, 1.24, 0.03], [-0.66, art_y - 0.02, art_z - 0.072], (0.29, 0.42, 0.52), unlit=True)
    # 2. Prawa ciepla plaszczyzna (swiatlo / otwartosc)
    add_box([0.92, 1.02, 0.03], [0.70, art_y + 0.09, art_z - 0.072], (0.80, 0.61, 0.41), unlit=True)
    # 3. Dolny pas ziemisty (kotwica horyzontu)
    add_box([2.36, 0.20, 0.03], [0.0, art_y - 0.58, art_z - 0.085], (0.43, 0.41, 0.37), unlit=True)
    # 4. Przekatna szara forma (napiecie / przejscie)
    add_box([0.11, 1.44, 0.03], [-0.06, art_y + 0.02, art_z - 0.095], (0.22, 0.25, 0.28), unlit=True, euler=[0, 0, 18])
    # 5. Neutralna kula / tarcza na styku barw (punkt skupienia uwagi)
    disc = vizshape.addCylinder(height=0.04, radius=0.33, axis=vizshape.AXIS_Z, slices=32)
    disc.setPosition([0.08, art_y + 0.05, art_z - 0.10])
    disc.color((0.88, 0.85, 0.77))
    disc.disable(viz.LIGHTING)
    # 6. Mniejszy akcent rdzawej terakoty po lewej
    accent = vizshape.addCylinder(height=0.03, radius=0.13, axis=vizshape.AXIS_Z, slices=24)
    accent.setPosition([-0.72, art_y + 0.26, art_z - 0.105])
    accent.color((0.68, 0.38, 0.29))
    accent.disable(viz.LIGHTING)
    # 7. Delikatna jasna krawedz nad przelamaniem
    add_box([0.62, 0.05, 0.02], [0.56, art_y - 0.28, art_z - 0.105], (0.95, 0.93, 0.89), unlit=True)


build_gallery()

# Tablica 3D w przestrzeni swiata (bezpieczna dla obrazu stereo OpenXR)
plaque_board = add_box([3.35, 0.62, 0.03], [0.0, 0.90, 4.72], (0.16, 0.19, 0.20), unlit=True)
plaque_text = viz.addText3D('')
plaque_text.alignment(viz.ALIGN_CENTER_CENTER)
plaque_text.setPosition([0.0, 0.90, 4.69])
plaque_text.setScale([0.072, 0.072, 0.072])
plaque_text.color(0.96, 0.95, 0.91)
plaque_text.disable(viz.LIGHTING)

hint_text = viz.addText3D(
    'ENTER/A: start  |  SPACJA/spust: dalej  |  1-3/0: widoki\n'
    'P: pauza  |  H: napisy  |  E/B: koniec  |  R: reset  |  ESC: wyjscie'
)
hint_text.alignment(viz.ALIGN_CENTER_CENTER)
hint_text.setPosition([0.0, 0.42, 4.72])
hint_text.setScale([0.044, 0.044, 0.044])
hint_text.color(0.32, 0.34, 0.35)
hint_text.disable(viz.LIGHTING)
# -------------------------------------------------------------

# ----- BIOPAC FOOTER / STOPKA BIOPAC -----
# NDT: WorldViz biopacndt. TTL: physical parallel port via vizparallel.
# NDT: zdarzenia sieciowe. TTL: fizyczny port LPT przez vizparallel.
server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0


def marker_error(exc):
    global marker_failed, ttl_state
    marker_failed = True
    ttl_queue.clear()
    ttl_state = 'IDLE'
    print('MARKER ERROR / BLAD MARKERA:', MARKER_MODE, exc)
    if ttl is not None:
        try:
            ttl.write(0, TTL_PORT)
        except Exception as reset_error:
            print('TTL ZERO FAILED / BLAD ZEROWANIA:', reset_error)


if MARKER_MODE not in ('OFF', 'TTL', 'NDT'):
    raise ValueError('MARKER_MODE must be OFF, TTL or NDT')

try:
    if MARKER_MODE == 'NDT':
        import biopacndt
        server = biopacndt.AcqNdtQuickConnect()
        if server is None:
            raise RuntimeError('No AcqKnowledge server / Brak serwera')
    elif MARKER_MODE == 'TTL':
        if type(TTL_PORT) is not int or TTL_PORT <= 0:
            raise ValueError('Set verified TTL_PORT / Ustaw sprawdzony TTL_PORT')
        if TTL_PULSE_SECONDS <= 0 or TTL_GAP_SECONDS <= 0:
            raise ValueError(
                'TTL times must be positive / Czasy TTL musza byc dodatnie'
            )
        import vizparallel
        ttl = vizparallel
        ttl.write(0, TTL_PORT)
    print(
        'MARKER MODE / TRYB:',
        MARKER_MODE,
        '(verify recording / sprawdz zapis)',
    )
except Exception as exc:
    marker_error(exc)


def ttl_tick():
    # Serialize pulses and leave a zero gap / Kolejkuj impulsy i rozdzielaj zerem.
    global ttl_state, ttl_deadline
    if MARKER_MODE != 'TTL' or marker_failed:
        return
    now = time.monotonic()
    try:
        if ttl_state == 'HIGH' and now >= ttl_deadline:
            ttl.write(0, TTL_PORT)
            ttl_state = 'GAP'
            ttl_deadline = time.monotonic() + TTL_GAP_SECONDS
        elif ttl_state == 'GAP' and now >= ttl_deadline:
            ttl_state = 'IDLE'
        if ttl_state == 'IDLE' and ttl_queue:
            code, name = ttl_queue.popleft()
            ttl.write(code, TTL_PORT)
            sent = time.monotonic()
            ttl_state = 'HIGH'
            ttl_deadline = sent + TTL_PULSE_SECONDS
            print('TTL WRITE / ZAPIS', sent, code, name)
    except Exception as exc:
        marker_error(exc)


def marker(code, name):
    if type(code) is not int or not 1 <= code <= 255:
        raise ValueError('Marker code must be 1..255 / Kod musi byc 1..255')
    print('MARKER REQUEST / ZADANIE', time.monotonic(), MARKER_MODE, code, name)
    if MARKER_MODE == 'OFF':
        return
    if marker_failed:
        print('NOT SENT / NIE WYSLANO:', code, name)
        return
    if MARKER_MODE == 'NDT':
        try:
            server.insertGlobalEvent('stimulus', str(code), name)
        except Exception as exc:
            marker_error(exc)
    else:
        ttl_queue.append((code, name))
        if ttl_state == 'IDLE':
            ttl_tick()
        else:
            print('TTL QUEUED / W KOLEJCE:', code, name)


def marker_shutdown():
    if MARKER_MODE == 'TTL' and ttl is not None:
        if ttl_state == 'HIGH' or ttl_queue:
            print(
                'TTL interrupted / Przerwany impuls lub kolejka:',
                len(ttl_queue),
            )
        ttl_queue.clear()
        try:
            ttl.write(0, TTL_PORT)
        except Exception as exc:
            marker_error(exc)


# ----- LOGIKA DOSWIADCZENIA MBCT / DECENTRACJA -----
MESSAGES = {
    'IDLE': (
        'Dzieło pozostaje, oceny się zmieniają\n'
        'Rozejrzyj się spokojnie po galerii.\n'
        'Naciśnij ENTER lub A, aby rozpocząć.'
    ),
    'INTRO_ART': (
        'Przez chwilę po prostu patrz na obraz.\n'
        'Nie musisz go nazywać ani oceniać.\n'
        'Zauważ kolory, odległości i kształty.'
    ),
    'OPINION_1': (
        'Opinia 1 z 3:\n'
        '„Sztywne i chłodne zestawienie form —\n'
        'brakuje tu swobody, ruchu i życia.”'
    ),
    'OPINION_2': (
        'Opinia 2 z 3:\n'
        '„Zwykła gra proporcji i kontrastów.\n'
        'Nic głębszego poza prostą geometrią.”'
    ),
    'OPINION_3': (
        'Opinia 3 z 3:\n'
        '„Ta przestrzeń daje wytchnienie —\n'
        'światło i barwa porządkują napięcie.”'
    ),
    'ART_ONLY_PROMPT': (
        'Wszystkie opinie teraz znikają.\n'
        'Obraz się nie zmienił.\n'
        'Zostań chwilę przy samym dziele.'
    ),
    'CLOSING': (
        'Co zauważasz, gdy słowa znikają,\n'
        'a samo dzieło pozostaje na miejscu?\n'
        'Nie ma jednej właściwej odpowiedzi.'
    ),
    'PAUSED': (
        'Pauza\n'
        'Możesz przerwać w dowolnym momencie (ESC).\n'
        'Naciśnij P, aby wrócić do ćwiczenia.'
    ),
    'ENDED': (
        'Dziękujemy za udział w ćwiczeniu.\n'
        'Zauważ otoczenie wokół siebie.\n'
        'R — nowy początek  |  ESC — wyjście.'
    ),
}

EVENT_CODES = {
    'INTRO_ART': 10,
    'OPINION_1': 11,
    'OPINION_2': 12,
    'OPINION_3': 13,
    'ART_ONLY': 14,
    'CLOSING': 15,
}

MANUAL_ORDER = ['OPINION_1', 'OPINION_2', 'OPINION_3', 'ART_ONLY']

started = None
ended = False
paused = False
closing = False
show_text = True
elapsed = 0.0
manual_stage = None
active_stage = 'IDLE'
last_board_visible = None
last_message = None


def set_plaque(visible, message=''):
    global last_board_visible, last_message
    actual_visible = bool(visible and show_text)
    if actual_visible != last_board_visible:
        plaque_board.visible(actual_visible)
        plaque_text.visible(actual_visible)
        last_board_visible = actual_visible
    if actual_visible and message != last_message:
        plaque_text.message(message)
        last_message = message


def auto_stage_for(sec):
    if sec < STAGE_INTRO_END:
        return 'INTRO_ART'
    if sec < STAGE_OPINION_1_END:
        return 'OPINION_1'
    if sec < STAGE_OPINION_2_END:
        return 'OPINION_2'
    if sec < STAGE_OPINION_3_END:
        return 'OPINION_3'
    if sec < STAGE_ART_ONLY_END:
        return 'ART_ONLY'
    return 'CLOSING'


def emit_stage_marker(stage):
    code = EVENT_CODES.get(stage)
    if code is not None:
        marker(code, stage)


def refresh_view():
    global active_stage
    if not show_text:
        set_plaque(False)
        hint_text.visible(False)
        return
    hint_text.visible(True)

    if ended:
        active_stage = 'ENDED'
        set_plaque(True, MESSAGES['ENDED'])
        return
    if paused:
        set_plaque(True, MESSAGES['PAUSED'])
        return
    if started is None:
        if manual_stage is not None:
            if manual_stage == 'ART_ONLY':
                set_plaque(False)
            else:
                set_plaque(True, MESSAGES[manual_stage])
        else:
            active_stage = 'IDLE'
            set_plaque(True, MESSAGES['IDLE'])
        return

    stage = manual_stage if manual_stage is not None else auto_stage_for(elapsed)
    if stage != active_stage:
        active_stage = stage
        emit_stage_marker(stage)

    if stage == 'ART_ONLY':
        # W trybie automatycznym pokazujemy krotka zachete, potem samo dzielo.
        if manual_stage is None and (elapsed - STAGE_OPINION_3_END) < ART_ONLY_PROMPT_SECONDS:
            set_plaque(True, MESSAGES['ART_ONLY_PROMPT'])
        else:
            set_plaque(False)
    else:
        set_plaque(True, MESSAGES[stage])


def start():
    global started, ended, paused, elapsed, manual_stage, active_stage
    if not closing and started is None:
        started = time.monotonic()
        ended = False
        paused = False
        elapsed = 0.0
        manual_stage = None
        active_stage = 'IDLE'
        marker(1, 'START')
        refresh_view()


def end():
    global started, ended, paused, manual_stage
    if started is not None:
        started = None
        ended = True
        paused = False
        manual_stage = None
        marker(2, 'END')
        refresh_view()


def abort():
    global started
    if started is not None:
        started = None
        marker(4, 'ABORT')


def reset():
    global ended, paused, elapsed, manual_stage, active_stage
    if closing:
        return
    abort()
    ended = False
    paused = False
    elapsed = 0.0
    manual_stage = None
    active_stage = 'IDLE'
    home()
    marker(5, 'RESET')
    refresh_view()


def test_marker():
    if not closing:
        marker(3, 'TEST')


def set_manual_stage(stage):
    global manual_stage, active_stage
    if closing:
        return
    manual_stage = stage
    if started is not None:
        active_stage = stage
        emit_stage_marker(stage)
    else:
        active_stage = stage
        emit_stage_marker(stage)
    refresh_view()


def space_action():
    if closing:
        return
    if started is None:
        # W spoczynku SPACE/spust zachowuje role markera testowego z protokol_biopac.md.
        test_marker()
        return
    current = manual_stage if manual_stage is not None else active_stage
    if current in MANUAL_ORDER:
        next_idx = (MANUAL_ORDER.index(current) + 1) % len(MANUAL_ORDER)
    else:
        next_idx = 0
    set_manual_stage(MANUAL_ORDER[next_idx])


def toggle_pause():
    global paused
    if closing or started is None:
        return
    paused = not paused
    refresh_view()


def toggle_text():
    global show_text
    show_text = not show_text
    refresh_view()


def update():
    global elapsed
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    look()
    buttons.update()
    if started is not None and not paused:
        dt = min(max(viz.getFrameElapsed(), 0.0), 0.1)
        elapsed = min(SESSION_SECONDS, elapsed + dt)
        if elapsed >= SESSION_SECONDS:
            end()
            return
    refresh_view()


buttons = ControllerButtons(
    display,
    [
        ('CONTROLLER_A_BUTTON', start),
        ('CONTROLLER_TRIGGER_BUTTON', space_action),
        ('CONTROLLER_B_BUTTON', end),
    ],
)
vizact.onkeydown(viz.KEY_RETURN, start)
vizact.onkeydown(' ', space_action)
vizact.onkeydown('t', test_marker)
vizact.onkeydown('1', set_manual_stage, 'OPINION_1')
vizact.onkeydown('2', set_manual_stage, 'OPINION_2')
vizact.onkeydown('3', set_manual_stage, 'OPINION_3')
vizact.onkeydown('0', set_manual_stage, 'ART_ONLY')
vizact.onkeydown('p', toggle_pause)
vizact.onkeydown('h', toggle_text)
vizact.onkeydown('e', end)
vizact.onkeydown('r', reset)
vizact.onkeydown(viz.KEY_HOME, home)


def request_exit():
    global closing
    if closing:
        return
    closing = True
    abort()
    # update() drains queued TTL pulses before quit / zakoncz impulsy przed wyjsciem.


def on_exit():
    # Forced close can truncate TTL; always try to reset to zero.
    # Wymuszone zamkniecie moze skrocic impuls; sprobuj wyzerowac.
    if not closing:
        abort()
    marker_shutdown()


vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT, on_exit)
vizact.onupdate(0, update)

refresh_view()
print('Nieruchoma forma, zmienne oceny | tryb:', mode)
print(
    'ENTER/A: START | SPACE/spust: TEST (przed startem) / dalej (w sesji) | '
    '1/2/3/0: widoki | T: TEST | P: pauza | H: napisy | E/B: END | '
    'R: RESET | HOME: widok | ESC: wyjscie'
)
