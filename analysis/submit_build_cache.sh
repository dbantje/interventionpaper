#!/bin/bash
# Slurm wrapper for build_cache.py. All arguments are passed on to build_cache.py.
# Submit from analysis/ (the job runs in the submission directory; the log folder must exist):
#
#   mkdir -p logs
#   sbatch submit_build_cache.sh --version v11 --output-root /p/projects/ariadne/scenarioLCA/output \
#       --remind-folder /p/projects/ariadne/scenarioLCA/remind_runs/custom_v11 \
#       --remind-suffix _w_redistribution.mif --expected-files 54
#
# The conda environment needs premise for the regional dataset (otherwise it is skipped).
#SBATCH --partition=standard
#SBATCH --qos=short
#SBATCH --job-name=build-cache
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --account=remind-r
#SBATCH --cpus-per-task=16
#SBATCH --time=00-00:20:00

set -euo pipefail

if [ "$#" -eq 0 ]; then
    echo "No arguments given; at least --version is required (see python build_cache.py --help)." >&2
    exit 1
fi

echo "------------------------------------------------------------"
echo "SLURM JOB ID: ${SLURM_JOB_ID:-none}"
echo "Working directory: $(pwd)"
echo "Arguments: $*"
echo "------------------------------------------------------------"

if [ ! -f build_cache.py ]; then
    echo "build_cache.py not found; submit the job from the analysis/ folder." >&2
    exit 1
fi

set +u  # activation scripts may use unset variables
source activate scenarioLCA
set -u

srun python build_cache.py "$@"
