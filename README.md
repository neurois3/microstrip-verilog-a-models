# Microstrip Verilog-A Models

A collection of Verilog-A models for simulating microstrip circuits in ngspice using the OSDI interface.

The models are based on analytical and empirical equations and allow circuit simulations using physical dimensions and substrate properties directly.

## Available Models

| Model | Description |
|---|---|
| `microstrip_line_d<N>` | Single microstrip line |
| `microstrip_coupled_line<M>_d<N>` | Multiple coupled microstrip lines |
| `microstrip_open` | Microstrip open end |
| `microstrip_via_hole` | Microstrip grounding via hole |

- `M`: Number of coupled lines (2–9)
- `N`: Number of LC ladder sections (1, 3, 5, 10, or 20)

A total of 47 models are provided.

## Requirements

- ngspice with OSDI support
- OpenVAF
- Python 3

## Build

Generate the Verilog-A source files:

```sh
python build_microstrip_models.py
```

Compile the models using OpenVAF on Windows:

```bat
compile.bat
```

The generated Verilog-A and OSDI files are stored in the `verilog-a/` and `osdi/` directories, respectively.

## Usage

Include the OSDI loading file in your ngspice netlist:

```spice
.include 'pre_osdi_microstrip_models.spice'
```

The following example demonstrates a two-port S-parameter simulation of a single microstrip line.

```spice
Example of a microstrip line

.include '../pre_osdi_microstrip_models.spice'
.param w=455.0e-6 h=200.0e-6 len=10e-3 epsilon_r=3.34 tan_d=0.0037 fnom=1e9

* microstrip line
N1  n01 n02 0   single_line
V1  n01 0       dc 0 portnum 1 z0 50
V2  n02 0       dc 0 portnum 2 z0 50
.model single_line microstrip_line_d10 (
+ w={w} h={h} len={len} epsilon_r={epsilon_r} tan_d={tan_d} fnom={fnom}
+ )

.control
    sp lin 401 100MEG 10G
    plot db(s_1_1) db(s_2_1) xlabel 'frequency' ylabel 's11 (reflection) and s21 (transmission)'
    plot cph(s_2_1)/pi*180.0 xlabel 'frequency' ylabel 'phase of s21 (degree)'
.endc
.end
```

## Examples

Example netlists are provided in the `examples/` directory.

Run the following commands from the root directory of this repository:

```sh
ngspice examples/example_microstrip_line.spice
ngspice examples/example_5th_order_bandpass.spice
```

## Limitations

- The transmission line models use quasi-static approximations and lumped LC ladder networks.
- Conductor thickness and conductor losses are not taken into account.
- Dielectric losses are approximated using capacitor series resistances calculated at the nominal frequency (`fnom`).
- Multiple coupled lines are approximated using pairwise coupling.
- The open-end and via-hole models are represented by a lumped capacitance and inductance, respectively.

The number of LC ladder sections should be selected according to the electrical length of the transmission line and the required simulation accuracy.

## References

- [Qucs Technical Documentation](https://qucs.sourceforge.net/tech/technical.html)

## License

This project is licensed under the MIT license.
See the [LICENSE](LICENSE) file for details.
