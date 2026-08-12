# Threat model

The policy issuer wants to restrict the use, destination, or lifetime of a stablecoin while retaining enough ERC-20 compatibility for DeFi integration. Users are rational and may deploy contracts, split positions, obtain flash liquidity, wrap claims, or bridge representations. Approved venues may be honest in isolation but compose with contracts the issuer has not reviewed. Validators and the base chain are assumed to operate correctly; compromised issuer keys and consensus failures are outside the first experiment.

The protected property is semantic, not merely accounting-based: an unapproved beneficiary should not obtain a transferable claim whose economic value derives from restricted units. A direct token transfer rule is therefore insufficient whenever an approved recipient can issue a substitute claim. The prototype isolates this mismatch. `PolicyStablecoin` correctly enforces its local predicate, while `ReceiptWrapper` preserves balances and still defeats the intended end-to-end policy.

The principal adversarial routes are wrapping, collateralisation, swaps through approved routers, cross-chain representations, private key transfer, and off-chain settlement against an on-chain claim. The paper distinguishes properties enforceable by one contract from those that require ecosystem governance, identity, or restrictions on composability.

