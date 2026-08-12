// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @notice Minimal research token whose transfer policy is deliberately local.
/// @dev This is an experimental artefact, not production financial software.
contract PolicyStablecoin {
    string public constant name = "Policy Stablecoin";
    string public constant symbol = "PUSD";
    uint8 public constant decimals = 18;

    address public immutable issuer;
    uint64 public immutable expiry;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    mapping(address => bool) public approvedVenue;
    uint256 public totalSupply;

    error Unauthorized();
    error PolicyViolation();
    error Expired();
    error InsufficientBalance();
    error InsufficientAllowance();

    event Transfer(address indexed from, address indexed to, uint256 amount);
    event Approval(address indexed owner, address indexed spender, uint256 amount);
    event VenueSet(address indexed venue, bool approved);

    constructor(uint64 lifetime) {
        issuer = msg.sender;
        expiry = uint64(block.timestamp) + lifetime;
    }

    function setVenue(address venue, bool approved) external {
        if (msg.sender != issuer) revert Unauthorized();
        approvedVenue[venue] = approved;
        emit VenueSet(venue, approved);
    }

    function mint(address to, uint256 amount) external {
        if (msg.sender != issuer) revert Unauthorized();
        totalSupply += amount;
        balanceOf[to] += amount;
        emit Transfer(address(0), to, amount);
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        uint256 permitted = allowance[from][msg.sender];
        if (permitted < amount) revert InsufficientAllowance();
        if (permitted != type(uint256).max) allowance[from][msg.sender] = permitted - amount;
        _transfer(from, to, amount);
        return true;
    }

    function _transfer(address from, address to, uint256 amount) internal {
        if (block.timestamp >= expiry) revert Expired();
        // Direct payments are allowed only when one endpoint is an approved venue.
        if (!approvedVenue[from] && !approvedVenue[to]) revert PolicyViolation();
        if (balanceOf[from] < amount) revert InsufficientBalance();
        unchecked { balanceOf[from] -= amount; }
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
    }
}

