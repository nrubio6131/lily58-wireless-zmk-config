# Lily58: capas compatibles con Totem

Esta configuracion conserva el QWERTY y las teclas adicionales de la Lily58. Las capas NAV, SYM y ADJ usan las mismas posiciones de letras que en el Totem. Los atajos Z/X/C/V ya no usan tap dance: en BASE escriben inmediatamente.

| Accion | Lily58 |
| --- | --- |
| NAV | Mantener el tercer pulgar izquierdo (toque: Tab) |
| Enter con NAV | Mantener NAV y pulsar Espacio derecho |
| Esc / SYM | Tocar el segundo pulgar derecho para Esc; mantenerlo para SYM |
| Bloq Mayus / Shift | Tocar el tercer pulgar derecho para Bloq Mayus; mantenerlo para Shift |
| ADJ | SYM + Espacio izquierdo |
| Mouse | Mantener B |
| Enye | Mantener N unos 200 ms, o SYM + N |

En NAV, Q/W/E/R/T hacen deshacer/cortar/copiar/pegar/rehacer; A/S/D/F cambian ventana o pestana; G envia Alt+F4; C envia Windows+Shift+S y V envia Windows+D para mostrar el escritorio. I/J/K/L dan las flechas. La fila numerica de NAV da F1-F12: F1-F10 encima de 1-0, F11 sobre Esc y F12 sobre Backspace.

En SYM estan los simbolos y el teclado numerico igual que en el Totem. ADJ conserva los perfiles Bluetooth 0-4 en las teclas numericas 1-5. En las posiciones de letras, T selecciona salida USB y P salida Bluetooth; las teclas de funcion siguen el grupo de F1-F12 del Totem. Asi, F1-F12 tienen dos accesos en la Lily58.

Los pulgares en BASE quedan: `Alt | Win | Tab/NAV | Espacio` a la izquierda y `Espacio | Esc/SYM | Bloq Mayus/Shift | Supr` a la derecha. En el tercer pulgar derecho, un toque activa Bloq Mayus y mantenerlo activa Shift. El Shift izquierdo sigue dedicado. Windows tambien sigue siendo una tecla dedicada, apta para abrir Inicio y para atajos mantenidos. NAV + Espacio derecho envia Enter; el Enter del extremo derecho tambien sigue disponible. ADJ se activa con SYM + Espacio izquierdo.

El firmware izquierdo incluye ZMK Studio, KeyPeek y el reporte de ambas baterias para ZMK Battery Center. KeyPeek obtiene el mapa fisico completo de la Lily58 desde ZMK. Para usar KeyPeek por USB, conecta la mitad izquierda y selecciona ADJ + T antes de pulsar Connect. La mitad derecha no necesita el modulo KeyPeek, pero si su nuevo firmware al actualizar ambas mitades desde ZMK v0.3 a `main`.

GitHub Actions genera `lily58_left`, `lily58_right` y `settings_reset`. Usa `settings_reset` solo si necesitas rehacer los enlaces Bluetooth tras la actualizacion. La aplicacion de escritorio de KeyPeek esta en <https://github.com/srwi/keypeek>.

## Mapas graficos

Abre [la galeria interactiva](docs/keymap/index.html) para cambiar entre capas con botones o con las teclas 1-5. Tambien puedes abrir [las cinco capas en un SVG](docs/keymap/overview.svg). Cada capa tiene su propio SVG en `docs/keymap/`.

Despues de modificar `config/lily58.keymap`, regenera los mapas con:

```powershell
python scripts/render_keymap.py
```

