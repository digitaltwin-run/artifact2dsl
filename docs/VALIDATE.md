# VALIDATE

## Purpose

Compare the claims of several artifacts. Validation is observation-only: it is
not permission to edit any source.

## Syntax

`artifact2dsl validate LEFT RIGHT [...] [--rules FILE] [--dsl] [-o OUTPUT] [--compact] [--netlist FILE | --kicad-cli]`

## Inputs

Native artifacts, or existing `artifact2dsl` documents with `--dsl`. Claims are
compared only when their documents share an explicit namespace. A rules file
(`artifact2dsl.rules/v1`) selects facts across different namespaces and permits
`exact` or `numeric` comparison with a declared tolerance.

Numeric comparison refuses to compare two explicitly different units. Unit
conversion must be a separate, declared projection rather than an implicit guess.

## Outputs

A validation document on standard output or in `--output`. `blocked` means that
facts conflict, are missing, are ambiguous, or an input converter produced an
error. Automatic mode emits `UNEVALUABLE` when a pair of inputs has no shared
namespace; zero comparisons can never silently pass.

## Errors

Unequal facts are reported as `ARTIFACT-DRIFT-001`, missing or ambiguous facts as
`ARTIFACT-GAP-001`. Exit code 1 means a blocking result, exit code 2 an input
that could not be read or converted.

## Examples

`artifact2dsl validate panel.svg panel.kicad_pcb --rules examples/panel-dimensions.rules.json`
