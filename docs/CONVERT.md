# CONVERT

## Purpose

Convert native engineering artifacts into evidence-bound observation documents.
Conversion reads regular files only and never writes the source.

## Syntax

`artifact2dsl convert ARTIFACT... [-o OUTPUT] [--compact] [--netlist FILE | --kicad-cli]`

## Inputs

One or more artifacts. The installed converter is chosen by file suffix;
`artifact2dsl converters` lists the installed ones.

For schematics, add `--kicad-cli` or `--netlist FILE` if pin connectivity is
required. `--netlist` needs exactly one `.kicad_sch` input. A conversion without
a netlist is valid but advertises only the `eda.component` namespace.

## Outputs

One input returns one `artifact2dsl.document/v1`; multiple inputs return an
`artifact2dsl.bundle/v1`. The result goes to standard output or to `--output`.

## Errors

Exit code 1 means that a document carries an `error` or `critical` finding. Exit
code 2 means that an input could not be read or converted; the reason is printed
to standard error.

## Examples

`artifact2dsl convert board.kicad_pcb -o board.json`
