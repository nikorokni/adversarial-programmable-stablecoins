<div align="center">

# Adversarial Programmability in Stablecoins

### When a token obeys its rules but the economic policy still fails

[![Solidity](https://img.shields.io/badge/Solidity-0.8.24-363636?logo=solidity)](https://soliditylang.org/)
[![Foundry](https://img.shields.io/badge/Tested%20with-Foundry-f5a623)](https://book.getfoundry.sh/)
[![Paper](https://img.shields.io/badge/Research-working%20paper-6f42c1)](paper/adversarial-programmable-stablecoins.pdf)
[![License](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)

</div>

This repository studies a narrow but consequential question: **can a programmable stablecoin preserve a policy after its value is wrapped, collateralised, bridged, or otherwise composed with DeFi?** The accompanying paper introduces *semantic policy leakage*, the gap between a token contract correctly enforcing its local rule and a downstream protocol recreating an economically equivalent unrestricted claim.

The project is intentionally both analytical and executable. A restricted stablecoin blocks a direct Alice-to-Bob payment. An issuer-approved wrapper then accepts the same units and issues transferable receipts, allowing Bob to control the value without any forbidden transfer of the underlying token. The failure is therefore not reentrancy, access control, or arithmetic. It is a mismatch between the contract predicate and the economic requirement.

![Semantic policy leakage through an approved wrapper](figures/semantic_policy_leakage.png)

## Research contribution

- A requirements-led threat model for destination-bound, expiring, purpose-bound, and jurisdiction-bound stablecoins.
- A minimal Solidity counterexample that separates local token compliance from end-to-end policy compliance.
- Foundry unit and fuzz tests covering direct rejection, wrapper-based semantic laundering, and expiry.
- A reproducible network experiment relating policy escape to composability, bridge access, detection, and venue count.
- Design requirements for claim closure, redemption consistency, temporal monotonicity, upgrade continuity, and failure transparency.

## Repository map

```text
paper/main.tex              working paper and references
src/PolicyStablecoin.sol    restricted experimental stablecoin
src/ReceiptWrapper.sol      adversarial but accounting-correct wrapper
test/PolicyBypass.t.sol     unit and fuzz counterexamples
analysis/simulate.py        seeded protocol-network experiment
docs/THREAT_MODEL.md        actors, assets, assumptions, and exclusions
```

## Reproduce

Install [Foundry](https://book.getfoundry.sh/getting-started/installation), then run:

```bash
forge fmt --check
forge build
forge test -vvv
python3 analysis/simulate.py
python3 analysis/plot_results.py
```

Compile the paper with:

```bash
cd paper
pdflatex main.tex
pdflatex main.tex
```

## Core result

Let the stablecoin enforce a local predicate $P_T$ over its own transitions. Passing every transfer test establishes local compliance, but it does not establish that every claim derived along a protocol path continues to satisfy the intended economic policy. Adding a wrapper expands the set of reachable claims even if the stablecoin bytecode never changes. The security boundary must therefore include derived claims and redemption, or the restriction must be described honestly as ledger-local.

## Scope and safety

This is research software designed to make a specification failure observable. It is not an audited token, a compliance product, or financial advice. The prototype deliberately omits production features so that the policy boundary remains inspectable.

## Author

**Niko Rokni**  
[GitHub](https://github.com/nikorokni)
