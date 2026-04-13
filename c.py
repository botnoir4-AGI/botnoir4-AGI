import subprocess
# Coba tembak pake cURL terminal (biasanya lebih sakti dari library Python)
cmd = 'curl -A "Mozilla/5.0" "https://quote-api.jup.ag/v6/quote?inputMint=So11111111111111111111111111111111111111112&outputMint=DezXAZ8z7PnrnMc7LdSV22u4g&amount=1000000&slippageBps=100"'
print(subprocess.check_output(cmd, shell=True))