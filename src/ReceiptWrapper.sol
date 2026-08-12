// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

interface IPolicyToken {
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    function transfer(address to, uint256 amount) external returns (bool);
}

/// @notice Demonstrates semantic laundering: restricted PUSD enters an approved
/// venue while an unrestricted receipt becomes transferable outside the policy.
contract ReceiptWrapper {
    IPolicyToken public immutable underlying;
    mapping(address => uint256) public receiptBalance;

    constructor(IPolicyToken token) { underlying = token; }

    function deposit(uint256 amount) external {
        require(underlying.transferFrom(msg.sender, address(this), amount));
        receiptBalance[msg.sender] += amount;
    }

    function transferReceipt(address to, uint256 amount) external {
        require(receiptBalance[msg.sender] >= amount, "insufficient receipt");
        unchecked { receiptBalance[msg.sender] -= amount; }
        receiptBalance[to] += amount;
    }

    function redeem(uint256 amount) external {
        require(receiptBalance[msg.sender] >= amount, "insufficient receipt");
        unchecked { receiptBalance[msg.sender] -= amount; }
        require(underlying.transfer(msg.sender, amount));
    }
}

