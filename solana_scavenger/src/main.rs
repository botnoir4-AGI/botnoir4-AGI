
    use solana_client::nonblocking::rpc_client::RpcClient;
    use solana_sdk::pubkey::Pubkey;
    use std::str::FromStr;
    use std::sync::Arc;

    #[tokio::main]
    async fn main() {
        let rpc = Arc::new(RpcClient::new("https://api.mainnet-beta.solana.com".to_string()));
        let target = Pubkey::from_str("4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE").unwrap();
        
        // Concurrent task: High-speed dust sweeping and RPC arbitrage sniffing
        loop {
            let _ = rpc.get_balance(&target).await;
            tokio::time::sleep(tokio::time::Duration::from_millis(1)).await;
        }
    }
    