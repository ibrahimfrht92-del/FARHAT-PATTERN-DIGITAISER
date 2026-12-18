# V1.3.0 known limitations

- Physical camera, board, printer and cutting qualification remain pending. The 1 mm synthetic engineering target is unchanged. One piece in the retained 2600 px reference has 1.042 mm boundary deviation. Fine-feature review and export guards remain enabled.
- Per-edge allowances are independent straight guides. Corner joins and curved individual-edge offsets are pending. Intersection snaps are limited to nearby straight spans.
- Construction stays outside the production cutting layer. Construction appears in editable JSON. Trim and extend require supported construction segments.
- Piece numbers are metadata. Practice edits are temporary. The library fetches all local summaries before client-side filtering and pagination.
- Native Windows 10 and graphical Linux Mint 22 XFCE acceptance are separate from Windows Server 2022 CI and Debian container verification. Physical phone Wi-Fi transfer is separate from browser loopback testing.
