
#!/usr/bin/env bash

SESSION="${1:-}"

if [[ -z "$SESSION" ]]; then
    SESSION=$(colab sessions 2>/dev/null |
        sed -n 's/^\[\([^]]*\)\].*/\1/p' |
        head -n 1)
fi

if [[ -z "$SESSION" ]]; then
    echo "ERROR: Tidak ada session Colab aktif."
    exit 1
fi

echo "Monitoring session: $SESSION"

colab ssh -s "$SESSION" -- "$(cat <<'REMOTE'

export LC_ALL=C

GREEN="\033[38;5;82m"
YELLOW="\033[38;5;220m"
RED="\033[38;5;203m"
CYAN="\033[38;5;51m"
BLUE="\033[38;5;39m"
PURPLE="\033[38;5;141m"
GRAY="\033[38;5;240m"
WHITE="\033[97m"
RESET="\033[0m"
BOLD="\033[1m"

WIDTH=36
INTERVAL=2
LOG="/content/gen_t2i.log"
OUT="/content/out"

bar() {
    local label="$1"
    local percent="$2"
    local detail="$3"
    local color="$4"

    (( percent < 0 )) && percent=0
    (( percent > 100 )) && percent=100

    local filled=$((percent * WIDTH / 100))
    local empty=$((WIDTH - filled))

    printf "%-12s " "$label"
    printf "${color}"

    for ((i=0; i<filled; i++)); do
        printf "█"
    done

    printf "${GRAY}"

    for ((i=0; i<empty; i++)); do
        printf "░"
    done

    printf "${RESET} ${color}%3d%%${RESET}  %s\n" \
        "$percent" "$detail"
}

health_color() {
    if (( $1 >= 90 )); then
        printf "$RED"
    elif (( $1 >= 75 )); then
        printf "$YELLOW"
    else
        printf "$GREEN"
    fi
}

cpu_stat() {
    awk '/^cpu / {
        total=0
        for(i=2;i<=9;i++) total+=$i
        print total, $5+$6
    }' /proc/stat
}

read -r prev_total prev_idle < <(cpu_stat)

printf "\033[?25l"
trap 'printf "\033[?25h\033[0m\n"' EXIT
trap 'exit 0' INT TERM

while true; do

    sleep "$INTERVAL"

    # CPU
    read -r total idle < <(cpu_stat)

    delta_total=$((total - prev_total))
    delta_idle=$((idle - prev_idle))

    cpu=0
    if (( delta_total > 0 )); then
        cpu=$((100 * (delta_total-delta_idle) / delta_total))
    fi

    prev_total=$total
    prev_idle=$idle

    # GPU
    gpu_data=$(nvidia-smi \
        --query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,power.limit \
        --format=csv,noheader,nounits 2>/dev/null |
        head -n 1 | tr -d ' ')

    IFS=',' read -r gpu vram vram_total temp power power_limit \
        <<< "$gpu_data"

    gpu=${gpu:-0}
    vram=${vram:-0}
    vram_total=${vram_total:-0}
    temp=${temp:-0}

    vram_pct=0
    if (( vram_total > 0 )); then
        vram_pct=$((vram * 100 / vram_total))
    fi

    power_pct=$(awk -v p="$power" -v m="$power_limit" \
        'BEGIN {print (m>0)?int(p/m*100):0}')

    # RAM
    read -r ram_total ram_available < <(
        awk '
            /^MemTotal:/ {t=$2}
            /^MemAvailable:/ {a=$2}
            END {print t,a}
        ' /proc/meminfo
    )

    ram_used=$((ram_total - ram_available))
    ram_pct=$((ram_used * 100 / ram_total))

    ram_detail=$(awk -v u="$ram_used" -v t="$ram_total" \
        'BEGIN {printf "%.2f / %.2f GiB",u/1048576,t/1048576}')

    # DISK
    disk=$(df -P /content | awk 'NR==2 {
        gsub(/%/,"",$5); print $5
    }')

    # GENERATOR
    pid=$(pgrep -f '[p]ython[^ ]* .*gen_bamboo_t2i\.py' |
        head -n 1)

    count=$(find "$OUT" -type f -name "*.png" \
        2>/dev/null | wc -l)

    # DASHBOARD
    printf "\033[2J\033[H"

    printf "${CYAN}${BOLD}"
    echo "╔════════════════════════════════════════════════════════════════════╗"
    echo "║                   GOOGLE COLAB LIVE MONITOR                        ║"
    echo "╚════════════════════════════════════════════════════════════════════╝"
    printf "${RESET}"

    printf "${WHITE}Time:${RESET} %s\n" \
        "$(TZ=Asia/Jakarta date '+%Y-%m-%d %H:%M:%S WIB')"

    printf "${WHITE}GPU :${RESET} %s\n\n" \
        "$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null)"

    printf "${BOLD}${CYAN} RESOURCE UTILIZATION${RESET}\n"
    echo "────────────────────────────────────────────────────────────────────"

    bar "GPU LOAD" "$gpu" "Compute" "$GREEN"

    bar "GPU VRAM" "$vram_pct" \
        "${vram}/${vram_total} MiB" "$BLUE"

    bar "CPU LOAD" "$cpu" "CPU" "$(health_color "$cpu")"

    bar "RAM USED" "$ram_pct" \
        "$ram_detail" "$(health_color "$ram_pct")"

    bar "GPU TEMP" "$temp" "${temp}°C" \
        "$(health_color "$temp")"

    bar "GPU POWER" "$power_pct" \
        "${power}/${power_limit} W" "$PURPLE"

    bar "DISK USED" "$disk" "/content" \
        "$(health_color "$disk")"

    echo
    printf "${BOLD}${CYAN} GENERATOR STATUS${RESET}\n"
    echo "────────────────────────────────────────────────────────────────────"

    if [[ -n "$pid" ]]; then
        printf "Status       : ${GREEN}● RUNNING${RESET}\n"
        printf "PID          : %s\n" "$pid"
        printf "Elapsed      : %s\n" "$(ps -p "$pid" -o etime=)"
        printf "Process CPU  : %s%%\n" "$(ps -p "$pid" -o pcpu=)"
    else
        printf "Status       : ${YELLOW}● NOT RUNNING${RESET}\n"
    fi

    printf "Assets       : ${GREEN}%s PNG files${RESET}\n" "$count"

    if (( gpu >= 80 )); then
        printf "GPU state    : ${GREEN}COMPUTE ACTIVE${RESET}\n"
    elif (( gpu >= 1 )); then
        printf "GPU state    : ${CYAN}LOW UTILIZATION${RESET}\n"
    else
        printf "GPU state    : ${YELLOW}IDLE / WAITING${RESET}\n"
    fi

    if (( ram_pct >= 90 )); then
        printf "${RED}WARNING: Available RAM is low.${RESET}\n"
    fi

    echo
    printf "${BOLD}${CYAN} LATEST GENERATED ASSETS${RESET}\n"
    echo "────────────────────────────────────────────────────────────────────"

    find "$OUT" -type f -name "*.png" \
        -printf "%TY-%Tm-%Td %TH:%TM:%TS  %f\n" \
        2>/dev/null | sort -r | head -n 5

    echo
    printf "${BOLD}${CYAN} LIVE GENERATOR LOG${RESET}\n"
    echo "────────────────────────────────────────────────────────────────────"

    if [[ -f "$LOG" ]]; then
        tail -c 6000 "$LOG" |
            tr "\r" "\n" |
            sed '/^$/d' |
            tail -n 8
    else
        printf "${YELLOW}Log file not found.${RESET}\n"
    fi

    echo
    echo "────────────────────────────────────────────────────────────────────"
    printf "${GRAY}Refresh: %ss | CTRL+C to exit${RESET}\n" "$INTERVAL"

done
REMOTE
)"

