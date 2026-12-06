#! /usr/bin/env bash

# Installs nvm (https://github.com/nvm-sh/nvm) as a git checkout of the latest release tag
# in ~/.nvm, the same way the official 'git' install method does. On every run, the newest
# release tag is looked up and the checkout is updated when a newer version is available.

nvm_dir="${HOME}/.nvm"
nvm_repo="https://github.com/nvm-sh/nvm.git"

tue-install-system-now git

# Find the newest release tag, i.e. vX.Y.Z, without using the (rate limited) GitHub API
newest_version=$(git ls-remote --tags --refs --sort=-version:refname "${nvm_repo}" "v*" 2>/dev/null | awk '{print $2}' | sed 's#^refs/tags/##' | grep -E "^v[0-9]+\.[0-9]+\.[0-9]+$" | head -n 1)

installed_version=""
if [[ -d ${nvm_dir} ]]
then
    if ! git -C "${nvm_dir}" rev-parse --is-inside-work-tree &>/dev/null || [[ $(git -C "${nvm_dir}" rev-parse --show-toplevel) != "$(realpath "${nvm_dir}")" ]]
    then
        tue-install-error "'${nvm_dir}' exists, but is not a git checkout of nvm. Remove it and run this target again."
    fi
    installed_version=$(git -C "${nvm_dir}" describe --tags --exact-match 2>/dev/null)
    tue-install-debug "Installed nvm version: '${installed_version}'"
fi

tue-install-debug "Newest nvm version: '${newest_version}'"

needs_checkout=false
if [[ -z ${newest_version} ]]
then
    if [[ -z ${installed_version} ]]
    then
        tue-install-error "Could not determine the newest nvm version from '${nvm_repo}'"
    fi
    tue-install-warning "Could not determine the newest nvm version from '${nvm_repo}', keeping the installed version '${installed_version}'"
elif [[ ! -d ${nvm_dir} ]]
then
    tue-install-echo "Installing nvm ${newest_version}"
    tue-install-pipe git clone --quiet "${nvm_repo}" "${nvm_dir}" || tue-install-error "Failed to clone nvm into '${nvm_dir}'"
    needs_checkout=true
elif [[ ${installed_version} == "${newest_version}" ]]
then
    tue-install-debug "The newest version of nvm, '${newest_version}', is already installed"
else
    tue-install-echo "Updating nvm from '${installed_version:-unknown}' to '${newest_version}'"
    tue-install-pipe git -C "${nvm_dir}" remote set-url origin "${nvm_repo}" || tue-install-error "Failed to set the remote of '${nvm_dir}' to '${nvm_repo}'"
    tue-install-pipe git -C "${nvm_dir}" fetch --quiet --tags origin || tue-install-error "Failed to fetch the nvm tags"
    needs_checkout=true
fi

if [[ ${needs_checkout} == true ]]
then
    tue-install-pipe git -C "${nvm_dir}" -c advice.detachedHead=false checkout --quiet "${newest_version}" || tue-install-error "Failed to checkout nvm version '${newest_version}'"
fi
