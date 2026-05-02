# Patch: impl-1 payout-service Dockerfile — Build Fix

## Scope
`impl-1/payout-service/Dockerfile`

## Problem
The original Dockerfile runs `npm install --production` before `npm run build`.
`npm install --production` skips devDependencies, which includes `typescript` and `tsx`.
As a result `npm run build` (which calls `tsc`) fails because the TypeScript compiler
is not installed.

## Fix
Use a two-stage build:
1. Full `npm install` (including devDependencies) → compile TypeScript
2. Copy compiled output + production deps only to final stage

## Apply
Run `bash apply.sh` from this directory, or apply the patch manually with:
```
patch impl-1/payout-service/Dockerfile impl-1-dockerfile.patch
```
