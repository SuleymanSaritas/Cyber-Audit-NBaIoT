param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $ColabArguments
)
$ErrorActionPreference = 'Stop'
# Tokens remain in the dedicated Linux user's private configuration directory.
& wsl.exe --distribution Ubuntu-24.04 --user colab-agent -- /opt/colab-cli/bin/colab --auth=oauth2 @ColabArguments
exit $LASTEXITCODE
