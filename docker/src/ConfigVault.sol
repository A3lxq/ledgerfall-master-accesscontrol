// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/// @title ConfigVault
/// @notice Ledgerfall Labs' configuration vault, written proxy-upgrade
/// style: `initialize` sets ownership and config once, right after
/// deployment, instead of doing it in the constructor. Every real
/// upgradeable-proxy pattern guards that function with an `initialized`
/// flag so it can only ever run once. This one doesn't -- `initialize`
/// is a completely ordinary public function, callable by anyone, at any
/// time, as many times as they like.
contract ConfigVault {
    address public owner;
    uint256 public configValue;

    function initialize(address _owner, uint256 _configValue) external {
        owner = _owner;
        configValue = _configValue;
    }

    function setConfig(uint256 _v) external {
        require(msg.sender == owner, "not owner");
        configValue = _v;
    }

    function isSolved(address player) external view returns (bool) {
        return owner == player;
    }
}
