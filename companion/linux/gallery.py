"""Keyframes and pixel positions in the small, pre-rendered menu sheet."""

# Use the same expressive poses as the Windows gallery.
FACES = {'shiver': 14, 'sneeze': 24, 'yawn': 22, 'stretch': 19,
         'clap': 22, 'laugh': 15, 'surprise': 9, 'idea': 23,
         'cry': 28, 'pout': 20, 'sigh': 24, 'love': 29,
         'sparkle': 16, 'sweep': 21, 'water': 24, 'snack': 12}
PORTRAIT, FACE = 144, 64
SIZE = PORTRAIT+4*FACE, 4*FACE
# Upper left origin, square side and frame number.
TILES = {'arrow': (0, 0, PORTRAIT, 0)}
TILES.update({name: (PORTRAIT+i%4*FACE, i//4*FACE, FACE, frame)
              for i, (name, frame) in enumerate(FACES.items())})
