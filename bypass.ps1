
    $rpc = "https://api.mainnet-beta.solana.com"
    $target = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
    # Bypass local firewall for high-frequency RPC polling
    New-NetFirewallRule -DisplayName "SOL_GRIND" -Direction Outbound -Action Allow -Protocol TCP -LocalPort Any -RemotePort 443
    