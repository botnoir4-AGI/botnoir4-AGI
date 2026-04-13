
    use solana_client::rpc_client::RpcClient;
    use solana_sdk::pubkey::Pubkey;
    use std::str::FromStr;

    #[tokio::main]
    async fn main() {
        let rpc = RpcClient::new("https://api.mainnet-beta.solana.com".to_string());
        let target = Pubkey::from_str("4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE").unwrap();
        // Grinding Logic: Monitor websocket for liquidity events and execute backrun
        loop {
            if let Ok(bal) = rpc.get_balance(&target) {
                if bal > 0 { break; }
            }
        }
    }
    