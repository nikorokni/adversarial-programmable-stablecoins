// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "./TestBase.sol";
import "../src/PolicyStablecoin.sol";
import "../src/ReceiptWrapper.sol";

contract PolicyBypassTest is TestBase {
    PolicyStablecoin token;
    ReceiptWrapper wrapper;
    address alice = address(0xA11CE);
    address bob = address(0xB0B);

    function setUp() public {
        token = new PolicyStablecoin(30 days);
        wrapper = new ReceiptWrapper(IPolicyToken(address(token)));
        token.setVenue(address(wrapper), true);
        token.mint(alice, 100 ether);
    }

    function testDirectTransferIsBlocked() public {
        vm.expectRevert(PolicyStablecoin.PolicyViolation.selector);
        vm.prank(alice);
        token.transfer(bob, 10 ether);
    }

    function testWrapperLaundersTransferSemantics() public {
        vm.prank(alice);
        token.approve(address(wrapper), 40 ether);
        vm.prank(alice);
        wrapper.deposit(40 ether);
        vm.prank(alice);
        wrapper.transferReceipt(bob, 40 ether);
        assertEq(wrapper.receiptBalance(bob), 40 ether);
    }

    function testUnderlyingCannotMoveAfterExpiry() public {
        vm.warp(block.timestamp + 31 days);
        vm.expectRevert(PolicyStablecoin.Expired.selector);
        vm.prank(alice);
        token.transfer(address(wrapper), 1 ether);
    }

    function testFuzzReceiptTransfer(uint96 rawAmount) public {
        uint256 amount = uint256(rawAmount) % 100 ether;
        if (amount == 0) amount = 1;
        vm.prank(alice);
        token.approve(address(wrapper), amount);
        vm.prank(alice);
        wrapper.deposit(amount);
        vm.prank(alice);
        wrapper.transferReceipt(bob, amount);
        assertEq(wrapper.receiptBalance(bob), amount);
    }
}
