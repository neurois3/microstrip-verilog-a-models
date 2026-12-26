# Copyright (c) 2026 ペE
# Licensed under the MIT license. See LICENSE file in the project root.

import os
import shutil


MICROSTRIP_COMMON_HEADER ="""\
`include "constants.h"
`include "discipline.h"

`define ATTR(txt)
"""


MICROSTRIP_SINGLE_LINE_MACRO = """\
`define MICROSTRIP_SINGLE_LINE_MACRO(\\
    block_name,\\
    w, h, epsilon_r,\\
    l_single, c_single\\
)\\
    begin : block_name\\
        real u, a, b, fu;\\
        real epsilon_eff;\\
        real z0;\\
        /* Quasi-static effective relative permittivity */\\
        u   = w / h;\\
        a   = 1.0\\
            + 1.0 / 49.0 * ln((pow(u, 4.0) + pow(u / 52.0, 2.0)) / (pow(u, 4.0) + 0.432))\\
            + 1.0 / 18.7 * ln(1.0 + pow(u / 18.1, 3.0));\\
        b   = 0.564 * pow((epsilon_r - 0.9) / (epsilon_r + 3.0), 0.053);\\
        epsilon_eff = 0.5 * (epsilon_r + 1.0)\\
            + 0.5 * (epsilon_r - 1.0) * pow(1.0 + 10.0 / u, -a * b);\\
        /* Quasi-static characteristic impedance */\\
        fu  = 6.0 + (2.0 * `M_PI - 6.0)\\
            * exp(-pow(30.666 / u, 0.7528));\\
        z0  = 377.0 / (2.0 * `M_PI * sqrt(epsilon_eff))\\
            * ln(fu / u + sqrt(1.0 + pow(2.0 / u, 2.0)));\\
        /* Inductance and capacitance per unit length */\\
        l_single = sqrt(epsilon_eff) / 299792458.0 * z0;\\
        c_single = sqrt(epsilon_eff) / 299792458.0 / z0;\\
    end
"""


MICROSTRIP_COUPLED_LINE_MACRO = """\
`define MICROSTRIP_COUPLED_LINE_MACRO(\\
    block_name,\\
    w, h, s, epsilon_r,\\
    l_self, c_self, l_mutual, c_mutual\\
)\\
    begin : block_name\\
        real u, g, a, b, fu;\\
        real v, ae;\\
        real ao, bo, co, do_;\\
        real q1, q2, q3, q4, q5, q6, q7, q8, q9, q10;\\
        real epsilon_eff;\\
        real epsilon_eff_e, epsilon_eff_o;\\
        real z0, z0_e, z0_o;\\
        real l0_e, l0_o, c0_e, c0_o;\\
        /* Normalized dimensions */\\
        u   = w / h;\\
        g   = s / h;\\
        /* Quasi-static effective relative permittivity of single microstrip line */\\
        a   = 1.0\\
            + 1.0 / 49.0 * ln((pow(u, 4.0) + pow(u / 52.0, 2.0)) / (pow(u, 4.0) + 0.432))\\
            + 1.0 / 18.7 * ln(1.0 + pow(u / 18.1, 3.0));\\
        b   = 0.564 * pow((epsilon_r - 0.9) / (epsilon_r + 3.0), 0.053);\\
        epsilon_eff = 0.5 * (epsilon_r + 1.0)\\
            + 0.5 * (epsilon_r - 1.0) * pow(1.0 + 10.0 / u, -a * b);\\
        /* Quasi-static characteristic impedance of single microstrip line */\\
        fu  = 6.0 + (2.0 * `M_PI - 6.0)\\
            * exp(-pow(30.666 / u, 0.7528));\\
        z0  = 377.0 / (2.0 * `M_PI * sqrt(epsilon_eff))\\
            * ln(fu / u + sqrt(1.0 + pow(2.0 / u, 2.0)));\\
        /* Quasi-static effective relative permittivity of even mode */\\
        v   = u * (20.0 + pow(g, 2.0)) / (10.0 + pow(g, 2.0))\\
            + g * exp(-g);\\
        ae  = 1.0\\
            + 1.0 / 49.0 * ln((pow(v, 4.0) + pow(v / 52.0, 2.0)) / (pow(v, 4.0) + 0.432))\\
            + 1.0 / 18.7 * ln(1.0 + pow(v / 18.1, 3.0));\\
        epsilon_eff_e = 0.5 * (epsilon_r + 1.0)\\
            + 0.5 * (epsilon_r - 1.0) * pow(1.0 + 10.0 / v, -ae * b);\\
        /* Quasi-static effective relative permittivity of odd mode */\\
        ao  = 0.7287 * (epsilon_eff - 0.5 * (epsilon_r + 1.0))\\
            * (1.0 - exp(-0.179 * u));\\
        bo  = 0.747 * epsilon_r / (0.15 + epsilon_r);\\
        co  = bo - (bo - 0.207) * exp(-0.414 * u);\\
        do_ = 0.593 + 0.694 * exp(-0.562 * u);\\
        epsilon_eff_o = (0.5 * (epsilon_r + 1.0) + ao - epsilon_eff)\\
            * exp(-co * pow(g, do_)) + epsilon_eff;\\
        /* Quasi-static characteristic impedance of even mode */\\
        q1  = 0.8695 * pow(u, 0.194);\\
        q2  = 1.0 + 0.7519 * g + 0.189 * pow(g, 2.31);\\
        q3  = 0.1975\\
            + pow(16.6 + pow(8.4 / g, 6.0), -0.387)\\
            + 1.0 / 241.0 * ln(pow(g, 10.0) / (1.0 + pow(g / 3.4, 10.0)));\\
        q4  = q1 / q2 * 2.0\\
            / (exp(-g) * pow(u, q3) + (2.0 - exp(-g)) * pow(u, -q3));\\
        z0_e = sqrt(epsilon_eff / epsilon_eff_e) * z0\\
            / (1.0 - z0 / 377.0 * sqrt(epsilon_eff) * q4);\\
        /* Quasi-static characteristic impedance of odd mode */\\
        q5  = 1.794 + 1.14 * ln(1.0 + 0.638 / (g + 0.517 * pow(g, 2.43)));\\
        q6  = 0.2305\\
            + 1.0 / 281.3 * ln(pow(g, 10.0) / (1.0 + pow(g / 5.8, 10.0)))\\
            + 1.0 / 5.1 * ln(1.0 + 0.598 * pow(g, 1.154));\\
        q7  = (10.0 + 190.0 * pow(g, 2.0))\\
            / (1.0 + 82.3 * pow(g, 3.0));\\
        q8  = exp(-6.5 - 0.95 * ln(g) - pow(g / 0.15, 5.0));\\
        q9  = ln(q7) * (q8 + 1.0 / 16.5);\\
        q10 = q4 - q5 / q2 * pow(u, q6 * pow(u, -q9));\\
        z0_o = sqrt(epsilon_eff / epsilon_eff_o) * z0\\
            / (1.0 - z0 / 377.0 * sqrt(epsilon_eff) * q10);\\
        /* Even- and odd-mode inductances and capacitances per unit length */\\
        l0_e = sqrt(epsilon_eff_e) / 299792458.0 * z0_e;\\
        c0_e = sqrt(epsilon_eff_e) / 299792458.0 / z0_e;\\
        l0_o = sqrt(epsilon_eff_o) / 299792458.0 * z0_o;\\
        c0_o = sqrt(epsilon_eff_o) / 299792458.0 / z0_o;\\
        /* Inductances and capacitances per unit length */\\
        l_self = (l0_e + l0_o) / 2.0;\\
        c_self = (c0_e);\\
        l_mutual = (l0_e - l0_o) / 2.0;\\
        c_mutual = (c0_o - c0_e) / 2.0;\\
    end
"""


MICROSTRIP_OPEN_MACRO = """\
`define MICROSTRIP_OPEN_MACRO(\\
    block_name,\\
    w, h, epsilon_r,\\
    c_open\\
)\\
    begin : block_name\\
        real u, d_len;\\
        real l_single, c_single;\\
        /* Microstrip line parameters */\\
        `MICROSTRIP_SINGLE_LINE_MACRO(\\
            calc_single,\\
            w, h, epsilon_r,\\
            l_single, c_single\\
        )\\
        /* Microstrip open end model by Hammerstad */\\
        u = w / h;\\
        d_len = h * 0.102 * (u + 0.106) / (u + 0.264)\\
            * (1.166 + (epsilon_r + 1.0) / epsilon_r * (0.9 + ln(u + 2.475)));\\
        c_open = c_single * d_len;\\
    end
"""


MICROSTRIP_VIA_HOLE_MACRO = """\
`define MICROSTRIP_VIA_HOLE_MACRO(\\
    block_name,\\
    d, h,\\
    l_via_hole\\
)\\
    begin : block_name\\
        real r, a;\\
        r = d / 2.0;\\
        a = sqrt(pow(r, 2.0) + pow(h, 2.0));\\
        l_via_hole = `P_U0 / (2.0 * `M_PI)\\
            * (h * ln((h + a) / r)\\
            + 1.5 * (r - a));\\
    end
"""

def format_text(
    text: str = '',
    text_width: int = 100,
    indent: int = 0,
    white_spaces: int = 4,
    wrap: bool = True,
    wrap_offset: int = 4,
) -> str:

    blocks = []

    for line in text.splitlines():
        if not line:
            blocks.append('')
        else:
            line = ' ' * (white_spaces * indent) + line
            text_wrapped = False

            while True:
                if not wrap or len(line) < text_width:
                    blocks.append(line.rstrip())
                    break
                else:
                    start_index = white_spaces * indent + wrap_offset
                    start_index = start_index + wrap_offset if text_wrapped else start_index
                    index = line.rfind(' ', start_index, text_width)
                    if index == -1:
                        index = line.find(' ', text_width)
                    if index == -1:
                        blocks.append(line.rstrip())
                        break

                    blocks.append(line[0:index].rstrip())
                    line = ' ' * (white_spaces * indent + wrap_offset) + line[index + 1:]
                    text_wrapped = True

    return '\n'.join(blocks) + '\n'


def generate_microstrip_line_model(
    d: int,
) -> str:

    if d < 1:
        raise ValueError("The number of divisions must be positive.")

    code  = MICROSTRIP_COMMON_HEADER + '\n'
    code += MICROSTRIP_SINGLE_LINE_MACRO + '\n'

    # module declaration
    code += format_text(f'module microstrip_line_d{d} (p1, p2, gnd);', indent=0)
    code += '\n'

    # ports
    code += format_text('inout      p1, p2, gnd;', indent=1)
    code += format_text('electrical p1, p2, gnd;', indent=1)
    code += '\n'

    # electrical nodes
    code += format_text(
        f'electrical {", ".join(["n" + str(i) for i in range(d + 1)])};',
        indent=1, wrap_offset=11)

    code += format_text(
        f'electrical {", ".join(["nc" + str(i) for i in range(d + 1)])};',
        indent=1, wrap_offset=11)

    code += '\n'

    # parameters
    texts = [
        'parameter real w            = 0.42e-03  from (0:inf) `ATTR(info="Line width" unit="m");',
        'parameter real h            = 0.20e-03  from (0:inf) `ATTR(info="Substrate height" unit="m");',
        'parameter real epsilon_r    = 3.34      from [1:inf) `ATTR(info="Substrate relative permittivity");',
        'parameter real len          = 10.0e-03  from (0:inf) `ATTR(info="Line length" unit="m");',
        'parameter real tan_d        = 0.0037    from [0:inf) `ATTR(info="Substrate loss tangent");',
        'parameter real fnom         = 1.00e+09  from (0:inf) `ATTR(info="Nominal frequency" unit="Hz");',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap=False)
    code += '\n'

    # variable declarations
    ## Inductance and capacitance per unit length
    code += format_text('// Inductance and capacitance per unit length', indent=1)
    code += format_text('real l11, c11;', indent=1)
    code += '\n'

    ## Lumped-element parameters per segment
    code += format_text('// Lumped-element parameters per segment', indent=1)
    code += format_text('real l11_seg, c11_seg, r11_seg;', indent=1)
    code += '\n'

    # analog behavioral block
    code += format_text('analog begin', indent=1)
    code += '\n'

    ## Inductance and capacitance of single microstrip line
    code += format_text('// Inductance and capacitance of single microstrip line', indent=2)
    code += format_text('`MICROSTRIP_SINGLE_LINE_MACRO(', indent=2)
    code += format_text('calc_single,', indent=3)
    code += format_text('w, h, epsilon_r,', indent=3)
    code += format_text('l11, c11', indent=3)
    code += format_text(')', indent=2)
    code += '\n'

    ## Lumped-element parameters per segment
    code += format_text('// Lumped-element parameters per segment', indent=2)
    code += format_text(f'l11_seg = l11 * (len / {d:.1f});', indent=2)
    code += format_text(f'c11_seg = c11 * (len / {d:.1f});', indent=2)
    code += '\n'

    ## Equivalent series resistance per segment
    code += format_text('// Equivalent series resistance per segment', indent=2)
    code += format_text('r11_seg = tan_d / (2.0 * `M_PI * fnom * c11_seg);', indent=2)
    code += '\n'

    ## Port connections
    code += format_text('// Port connections', indent=2)
    code += format_text(f'V(p1, n{0}) <+ 0.0;', indent=2)
    code += format_text(f'V(p2, n{d}) <+ 0.0;', indent=2)
    code += '\n'

    ## Series inductances
    code += format_text('// Series inductances', indent=2)
    for i in range(d):
        code += format_text(
            f'{f"V(n{i}, n{i+1})":<12} <+ l11_seg * ddt(I(n{i}, n{i+1}));',
            indent=2)
    code += '\n'

    ## Shunt capacitances
    code += format_text('// Shunt capacitances', indent=2)
    for i in range(d + 1):
        code += format_text(
            f'{f"I(nc{i}, gnd)":<12} <+ c11_seg / 2.0 * ddt(V(nc{i}, gnd));' if i in (0, d) else
            f'{f"I(nc{i}, gnd)":<12} <+ c11_seg * ddt(V(nc{i}, gnd));',
            indent=2)
    code += '\n'

    ## Equivalent series resistances
    code += format_text('// Equivalent series resistances', indent=2)
    for i in range(d + 1):
        code += format_text(
            f'{f"V(n{i}, nc{i})":<12} <+ 2.0 * r11_seg * I(n{i}, nc{i});' if i in (0, d) else
            f'{f"V(n{i}, nc{i})":<12} <+ r11_seg * I(n{i}, nc{i});',
        indent=2)
    code += '\n'

    # end of analog block
    code += format_text('end', indent=1)
    code += '\n'

    # end of module
    code += format_text('endmodule', indent=0)

    return code


def generate_microstrip_coupled_line_model(
    n: int,
    d: int,
) -> str:

    if n < 2 or n > 9:
        raise ValueError("The number of lines must be between 2 and 9.")

    if d < 1:
        raise ValueError("The number of divisions must be positive.")

    INDICES_ALL = [(i, j) for i in range(1, n + 1) for j in range(i, n + 1)]
    INDICES_MUTUAL = [(i, j) for i in range(1, n) for j in range(i + 1, n + 1)]

    code  = MICROSTRIP_COMMON_HEADER + '\n'

    if n == 2:
        code += MICROSTRIP_COUPLED_LINE_MACRO + '\n'
    else:
        code += MICROSTRIP_SINGLE_LINE_MACRO + '\n'
        code += MICROSTRIP_COUPLED_LINE_MACRO + '\n'

    # module declaration
    ports = ['p' + str(i) for i in range(1, 2 * n + 1)]
    ports.append('gnd')

    code += format_text(f'module microstrip_coupled_line{n}_d{d} ({", ".join(ports)});',
        indent=0, wrap_offset=35 + len(str(d)))
    code += '\n'

    # ports
    code += format_text(f'inout      {", ".join(ports)};', indent=1, wrap_offset=11)
    code += format_text(f'electrical {", ".join(ports)};', indent=1, wrap_offset=11)
    code += '\n'

    # electrical nodes
    nodes = []
    for i in range(1, n + 1):
        nodes += [f'n{i}_{e}' for e in range(d + 1)]

    code += format_text(f'electrical {", ".join(nodes)};', indent=1, wrap_offset=11)
    code += '\n'

    nodes = []
    for i, j in INDICES_ALL:
        nodes += [f'nc{i}{j}_{e}' for e in range(d + 1)]

    code += format_text(f'electrical {", ".join(nodes)};', indent=1, wrap_offset=11)
    code += '\n'

    # parameters
    texts = [
        'parameter real w            = 0.42e-03  from (0:inf) `ATTR(info="Line width" unit="m");',
        'parameter real h            = 0.20e-03  from (0:inf) `ATTR(info="Substrate height" unit="m");',
        'parameter real epsilon_r    = 3.34      from [1:inf) `ATTR(info="Substrate relative permittivity");',
        'parameter real len          = 10.0e-03  from (0:inf) `ATTR(info="Line length" unit="m");',
        'parameter real tan_d        = 0.0037    from [0:inf) `ATTR(info="Substrate loss tangent");',
        'parameter real fnom         = 1.00e+09  from (0:inf) `ATTR(info="Nominal frequency" unit="Hz");',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap=False)
    code += '\n'

    if n == 2:
        code += format_text(
            'parameter real s            = 0.20e-03'
            '  from (0:inf) `ATTR(info="Line spacing" unit="m");',
            indent=1, wrap=False)
    else:
        for i in range(1, n):
            code += format_text(
                f'parameter real s{i}{i+1}          = 0.20e-03'
                f'  from (0:inf) `ATTR(info="Line spacing between lines {i} and {i+1}" unit="m");',
                indent=1, wrap=False)
    code += '\n'

    # variable declarations
    ## Inductance and capacitance of single microstrip line
    if n != 2:
        code += format_text('// Inductance and capacitance of single microstrip line', indent=1)
        code += format_text('real l_single, c_single;', indent=1)
        code += '\n'

    ## Self inductances and capacitances of coupled line pairs
    code += format_text('// Self inductances and capacitances of coupled line pairs', indent=1)
    for (i, j) in INDICES_MUTUAL:
        code += format_text(f'real l_self{i}{j}, c_self{i}{j};', indent=1)
    code += '\n'

    ## Inductances and capacitances per unit length
    code += format_text('// Inductances and capacitances per unit length', indent=1)
    texts = [
        f'real {", ".join([f"l{i}{j}" for (i, j) in INDICES_ALL])};',
        f'real {", ".join([f"c{i}{j}" for (i, j) in INDICES_ALL])};',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap_offset=5)
    code += '\n'

    ## Lumped-element parameters per segment
    code += format_text('// Lumped-element parameters per segment', indent=1)
    texts = [
        f'real {", ".join([f"l{i}{j}_seg" for (i, j) in INDICES_ALL])};',
        f'real {", ".join([f"c{i}{j}_seg" for (i, j) in INDICES_ALL])};',
        f'real {", ".join([f"r{i}{j}_seg" for (i, j) in INDICES_ALL])};',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap_offset=5)
    code += '\n'

    # analog behavioral block
    code += format_text('analog begin', indent=1)
    code += '\n'

    ## Inductance and capacitance of single microstrip line
    if n != 2:
        code += format_text('// Inductance and capacitance of single microstrip line', indent=2)
        code += format_text('`MICROSTRIP_SINGLE_LINE_MACRO(', indent=2)
        code += format_text('calc_single,', indent=3)
        code += format_text('w, h,', indent=3)
        code += format_text('epsilon_r, l_single, c_single', indent=3)
        code += format_text(')', indent=2)
        code += '\n'

    ## Coupled microstrip lines
    if n == 2:
        code += format_text('// Coupled microstrip lines', indent=2)
        code += format_text('`MICROSTRIP_COUPLED_LINE_MACRO(', indent=2)
        code += format_text('calc_12,', indent=3)
        code += format_text('w, h, s,', indent=3)
        code += format_text('epsilon_r, l_self12, c_self12, l12, c12', indent=3)
        code += format_text(')', indent=2)
        code += '\n'
    else:
        for (i, j) in INDICES_MUTUAL:
            distance = j - i
            spacing = f's{i}{i+1}' if distance == 1 else\
                      f'(s{i}{i+1}+s{i+1}{i+2}+w)' if distance == 2 else\
                      f'({"+".join([f"s{k}{k+1}" for k in range(i, j)])}+{distance - 1:.1f}*w)'

            code += format_text(f'// Coupled microstrip lines {i} and {j}', indent=2)
            code += format_text('`MICROSTRIP_COUPLED_LINE_MACRO(', indent=2)
            code += format_text(f'calc_{i}{j},', indent=3)
            code += format_text(f'w, h, {spacing},', indent=3)
            code += format_text(f'epsilon_r, l_self{i}{j}, c_self{i}{j}, l{i}{j}, c{i}{j}', indent=3)
            code += format_text(f')', indent=2)
            code += '\n'

    ## Self inductances and shunt capacitances
    code += format_text('// Self inductances and shunt capacitances', indent=2)

    if n == 2:
        code += format_text('l11 = l_self12;', indent=2)
        code += format_text('l22 = l_self12;', indent=2)
        code += '\n'
        code += format_text('c11 = c_self12;', indent=2)
        code += format_text('c22 = c_self12;', indent=2)
        code += '\n'
    else:
        for i in range(1, n + 1):
            code += format_text(
                f'l{i}{i} = {" + ".join([f"l_self{j}{k}" for j, k in INDICES_MUTUAL if i in (j, k)])}'
                f' - {n - 2:.1f} * l_single;',
                indent=2)
        code += '\n'
        for i in range(1, n + 1):
            code += format_text(
                f'c{i}{i} = {" + ".join([f"c_self{j}{k}" for j, k in INDICES_MUTUAL if i in (j, k)])}'
                f' - {n - 2:.1f} * c_single;',
                indent=2)
        code += '\n'

    ## Lumped-element parameters per segment
    code += format_text('// Lumped-element parameters per segment', indent=2)

    for i, j in INDICES_ALL:
        code += format_text(f'l{i}{j}_seg = l{i}{j} * (len / {d:.1f});', indent=2)
    code += '\n'

    for i, j in INDICES_ALL:
        code += format_text(f'c{i}{j}_seg = c{i}{j} * (len / {d:.1f});', indent=2)
    code += '\n'

    ## Equivalent series resistances per segment
    code += format_text('// Equivalent series resistances per segment', indent=2)

    for i, j in INDICES_ALL:
        code += format_text(f'r{i}{j}_seg = tan_d / (2.0 * `M_PI * fnom * c{i}{j}_seg);', indent=2)
    code += '\n'

    ## Port connections
    code += format_text('// Port connections', indent=2)
    for i in range(1, n + 1):
        code += format_text(f'{f"V(p{2*i-1}, n{i}_{0})":<14} <+ 0.0;', indent=2)
        code += format_text(f'{f"V(p{2*i  }, n{i}_{d})":<14} <+ 0.0;', indent=2)
    code += '\n'

    ## Self and mutual inductances
    for i in range(1, n + 1):
        code += format_text(
            f'// Self and mutual inductances (Line {i})',
            indent=2)

        for j in range(1, n + 1):
            for e in range(d):
                code += format_text(
                    f'{f"V(n{i}_{e}, n{i}_{e+1})":<18} <+ ' + (
                        f'l{i}{j}_seg * ddt(I(n{j}_{e}, n{j}_{e+1}));' if i <= j else
                        f'l{j}{i}_seg * ddt(I(n{j}_{e}, n{j}_{e+1}));'),
                    indent=2)
            code += '\n'

    ## Shunt capacitances
    for i in range(1, n + 1):
        code += format_text(
            f'// Shunt capacitances (Line {i})',
            indent=2)

        for e in range(d + 1):
            code += format_text(
                f'{f"I(nc{i}{i}_{e}, gnd)":<18} <+ ' + (
                    f'c{i}{i}_seg / 2.0 * ddt(V(nc{i}{i}_{e}, gnd));' if e in (0, d) else
                    f'c{i}{i}_seg * ddt(V(nc{i}{i}_{e}, gnd));'),
                indent=2)
        code += '\n'

    ## Coupling capacitances
    for i, j in INDICES_MUTUAL:
        code += format_text(
            f'// Coupling capacitances (Line {i} and {j})',
            indent=2)

        for e in range(d + 1):
            code += format_text(
                f'{f"I(nc{i}{j}_{e}, n{j}_{e})":<18} <+ ' + (
                    f'c{i}{j}_seg / 2.0 * ddt(V(nc{i}{j}_{e}, n{j}_{e}));' if e in (0, d) else
                    f'c{i}{j}_seg * ddt(V(nc{i}{j}_{e}, n{j}_{e}));'),
                indent=2)
        code += '\n'

    ## Equivalent series resistances of shunt capacitances
    for i in range(1, n + 1):
        code += format_text(
            f'// Equivalent series resistances of shunt capacitances (Line {i})',
            indent=2)

        for e in range(d + 1):
            code += format_text(
                f'{f"V(n{i}_{e}, nc{i}{i}_{e})":<18} <+ ' + (
                    f'2.0 * r{i}{i}_seg * I(n{i}_{e}, nc{i}{i}_{e});' if e in (0, d) else
                    f'r{i}{i}_seg * I(n{i}_{e}, nc{i}{i}_{e});'),
                indent=2)
        code += '\n'

    ## Equivalent series resistances of coupling capacitances
    for i, j in INDICES_MUTUAL:
        code += format_text(
            f'// Equivalent series resistances of coupling capacitances (Line {i} and {j})',
            indent=2)

        for e in range(d + 1):
            code += format_text(
                f'{f"V(n{i}_{e}, nc{i}{j}_{e})":<18} <+ ' + (
                    f'2.0 * r{i}{j}_seg * I(n{i}_{e}, nc{i}{j}_{e});' if e in (0, d) else
                    f'r{i}{j}_seg * I(n{i}_{e}, nc{i}{j}_{e});'),
                indent=2)
        code += '\n'

    # end of analog block
    code += format_text('end', indent=1)
    code += '\n'

    # end of module
    code += format_text('endmodule', indent=0)

    return code


def generate_microstrip_open_model() -> str:

    code  = MICROSTRIP_COMMON_HEADER + '\n'
    code += MICROSTRIP_SINGLE_LINE_MACRO + '\n'
    code += MICROSTRIP_OPEN_MACRO + '\n'

    # module declaration
    code += format_text('module microstrip_open (p1, gnd);', indent=0)
    code += '\n'

    # ports
    code += format_text('inout p1, gnd;', indent=1)
    code += format_text('electrical p1, gnd;', indent=1)
    code += '\n'

    # parameters
    texts = [
        'parameter real w            = 0.42e-03  from (0:inf) `ATTR(info="Line width" unit="m");',
        'parameter real h            = 0.20e-03  from (0:inf) `ATTR(info="Substrate height" unit="m");',
        'parameter real epsilon_r    = 3.34      from [1:inf) `ATTR(info="Substrate relative permittivity");',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap=False)
    code += '\n'

    # variable declarations
    code += format_text('real c_open;', indent=1)
    code += '\n'

    # analog behavioral block
    code += format_text('analog begin', indent=1)
    code += '\n'

    ## Open end capacitance
    code += format_text('// Open end capacitance', indent=2)
    code += format_text('`MICROSTRIP_OPEN_MACRO(', indent=2)
    code += format_text('calc_open,', indent=3)
    code += format_text('w, h, epsilon_r,', indent=3)
    code += format_text('c_open', indent=3)
    code += format_text(')', indent=2)
    code += '\n'

    ## Equivalent circuit
    code += format_text('// Equivalent circuit', indent=2)
    code += format_text('I(p1, gnd) <+ c_open * ddt(V(p1, gnd));', indent=2)
    code += '\n'

    # end of analog block
    code += format_text('end', indent=1)
    code += '\n'

    # end of module
    code += format_text('endmodule', indent=0)

    return code


def generate_microstrip_via_hole_model() -> str:

    code  = MICROSTRIP_COMMON_HEADER + '\n'
    code += MICROSTRIP_VIA_HOLE_MACRO + '\n'

    # module declaration
    code += format_text('module microstrip_via_hole (p1, gnd);', indent=0)
    code += '\n'

    # ports
    code += format_text('inout p1, gnd;', indent=1)
    code += format_text('electrical p1, gnd;', indent=1)
    code += '\n'

    # parameters
    texts = [
        'parameter real d = 0.30e-03  from (0:inf) `ATTR(info="Via hole diameter" unit="m");',
        'parameter real h = 0.20e-03  from (0:inf) `ATTR(info="Substrate height" unit="m");',
    ]
    for t in texts:
        code += format_text(t, indent=1, wrap=False)
    code += '\n'

    # variable declarations
    code += format_text('real l_via_hole;', indent=1)
    code += '\n'

    # analog behavioral block
    code += format_text('analog begin', indent=1)
    code += '\n'

    ## Via hole inductance
    code += format_text('// Via hole inductance', indent=2)
    code += format_text('`MICROSTRIP_VIA_HOLE_MACRO(', indent=2)
    code += format_text('calc_via_hole,', indent=3)
    code += format_text('d, h,', indent=3)
    code += format_text('l_via_hole', indent=3)
    code += format_text(')', indent=2)
    code += '\n'

    ## Equivalent circuit
    code += format_text('// Equivalent circuit', indent=2)
    code += format_text('V(p1, gnd) <+ l_via_hole * ddt(I(p1, gnd));', indent=2)
    code += '\n'

    # end of analog block
    code += format_text('end', indent=1)
    code += '\n'

    # end of module
    code += format_text('endmodule', indent=0)

    return code


if __name__ == '__main__':

    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verilog-a')
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    os.mkdir(output_dir)

    d_list = [1, 3, 5, 10, 20]
    n_list = [2, 3, 4, 5, 6, 7, 8, 9]
    file_list = []

    # Generate microstrip_line_d{d}.va
    for d in d_list:
        file = f'microstrip_line_d{d}.va'
        file_list.append(file)
        code = generate_microstrip_line_model(d)
        with open(os.path.join(output_dir, file), 'w') as f:
            f.write(code)

    # Generate microstrip_coupled_line{n}_d{d}.va
    for n in n_list:
        for d in d_list:
            file = f'microstrip_coupled_line{n}_d{d}.va'
            file_list.append(file)
            code = generate_microstrip_coupled_line_model(n, d)
            with open(os.path.join(output_dir, file), 'w') as f:
                f.write(code)

    # Generate microstrip_open.va
    file = 'microstrip_open.va'
    file_list.append(file)
    code = generate_microstrip_open_model()
    with open(os.path.join(output_dir, file), 'w') as f:
        f.write(code)

    # Generate microstrip_via_hole.va
    file = 'microstrip_via_hole.va'
    file_list.append(file)
    code = generate_microstrip_via_hole_model()
    with open(os.path.join(output_dir, file), 'w') as f:
        f.write(code)

    # Generate OSDI loading script
    with open('pre_osdi_microstrip_models.spice', 'w') as f:
        f.write('* Load microstrip OSDI models\n')
        f.write('.control\n')
        for file in file_list:
            name = os.path.splitext(file)[0]
            f.write(f'    pre_osdi osdi/{name}.osdi\n')
        f.write('.endc\n')

    # Print generated files
    print('Generated Verilog-A models:')
    for file in file_list:
        print(f'  {file}')
    
    print(f'\nTotal: {len(file_list)} models')

