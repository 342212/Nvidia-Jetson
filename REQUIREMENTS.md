# REV-A requirements

The owner specified a custom carrier for the genuine NVIDIA Jetson AGX Orin
64GB production module using KiCad 10. The developer kit and Thor are outside
the target definition.

The [A04 source register](documentation/nvidia/SOURCE_REGISTER.md) indexes
145 evidence records, including 15 [conflicts and gaps](engineering/requirements/document_conflicts.csv).
SOURCE_CHECKED indicates transcription evidence only. No contact assignment,
rail design or interface allocation has been approved.

A05 should confirm source applicability and address [missing references](documentation/nvidia/MISSING_REFERENCES.md).
A06 is reserved for controlled requirements with source revisions, acceptance
criteria and verification methods.

## C04-B2 · Connector evidence

[Manufacturer requirements](validation/C04B2_manufacturer_requirements.csv)
use a separate C04B2- namespace under the SRC-008 connector need.
The product specification adds conditional limits to the
[C03-D interface](engineering/architecture/connector/C03D_SYMBOL_FOOTPRINT_INTERFACE.md).
Do not import test stresses into rail requirements or change an A06
contact policy. Every entry requires review before design use.
