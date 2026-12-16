"""Dibujos de la cabecera: formas simples en los colores del sector, sin fotos ajenas."""

_MARCO = ('<svg class="dibujo" viewBox="0 0 400 300" role="img" aria-label="Ilustración" fill="none" '
          'stroke="var(--brillo)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
          '<circle cx="200" cy="150" r="128" fill="var(--brillo)" fill-opacity=".12" stroke="none"/>'
          '<circle cx="200" cy="150" r="92" fill="var(--brillo)" fill-opacity=".10" stroke="none"/>{}</svg>')

_FORMAS = {
    'coche': '<path d="M62 205v-42l34-10 36-48h112l48 48 46 12v40h-26"/><path d="M148 205h104M90 205H62"/>'
             '<path d="M146 118l-26 34h72v-34zM212 118v34h58l-34-34z"/>'
             '<circle cx="119" cy="206" r="28"/><circle cx="283" cy="206" r="28"/>'
             '<circle cx="119" cy="206" r="8" fill="var(--brillo)"/><circle cx="283" cy="206" r="8" fill="var(--brillo)"/>'
             '<path d="M40 244h320" stroke-opacity=".4"/>',
    'casa': '<path d="M72 144L200 52l128 92"/><path d="M98 132v112h204V132"/><path d="M176 244v-66h48v66"/>'
            '<path d="M120 158h34v32h-34zM246 158h34v32h-34z"/><path d="M258 94V66h26v46"/>'
            '<path d="M50 244h300" stroke-opacity=".4"/>',
    'movimiento': '<circle cx="232" cy="66" r="22"/><path d="M212 108l-44 64 52 30-14 62"/>'
                  '<path d="M212 108l52 34 46-10M204 120l-54-8-30 34M168 172l-30 48-52 8"/>'
                  '<path d="M300 210c20-14 30-36 30-60M322 236c26-20 40-50 40-86" stroke-opacity=".45"/>',
    'tienda': '<path d="M78 120l18-62h208l18 62"/><path d="M78 120c0 34 49 34 49 0 0 34 49 34 49 0 0 34 48 34 48 0 0 34 49 34 49 0 0 34 49 34 49 0"/>'
              '<path d="M98 152v92h204v-92"/><path d="M230 244v-64h44v64M124 180h72v36h-72z"/>'
              '<path d="M52 244h296" stroke-opacity=".4"/>',
}


def dibujo(nombre: str) -> str:
    return _MARCO.format(_FORMAS[nombre])
