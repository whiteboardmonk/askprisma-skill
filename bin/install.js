#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

const HOME = os.homedir();
const PKG_ROOT = path.resolve(__dirname, '..');
const SKILL_SRC = path.join(PKG_ROOT, 'skills', 'askprisma');
const GEMINI_EXT_JSON = path.join(PKG_ROOT, 'gemini-extension.json');

// --print-dir flag: just print the skills/askprisma path and exit
if (process.argv.includes('--print-dir')) {
  console.log(SKILL_SRC);
  process.exit(0);
}

// ── helpers ──────────────────────────────────────────────────────────────────

function mkdirp(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function copyDirRecursive(src, dest) {
  mkdirp(dest);
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDirRecursive(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

function binaryExists(name) {
  try {
    execSync(`which ${name}`, { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
}

function dirExists(p) {
  try {
    return fs.statSync(p).isDirectory();
  } catch {
    return false;
  }
}

// ── install targets ───────────────────────────────────────────────────────────

const targets = [
  {
    tool: 'Claude Code',
    binary: 'claude',
    dest: path.join(HOME, '.claude', 'skills', 'askprisma'),
    install(dest) {
      copyDirRecursive(SKILL_SRC, dest);
    },
  },
  {
    tool: 'Gemini CLI',
    binary: 'gemini',
    dest: path.join(HOME, '.gemini', 'extensions', 'askprisma'),
    install(dest) {
      // Copy skill into a skills/askprisma subdir
      copyDirRecursive(SKILL_SRC, path.join(dest, 'skills', 'askprisma'));
      // Copy gemini-extension.json to extension root
      fs.copyFileSync(GEMINI_EXT_JSON, path.join(dest, 'gemini-extension.json'));
    },
  },
  {
    tool: 'Codex CLI',
    binary: 'codex',
    dest: path.join(HOME, '.codex', 'skills', 'askprisma'),
    install(dest) {
      copyDirRecursive(SKILL_SRC, dest);
    },
  },
  {
    tool: 'OpenCode',
    binary: 'opencode',
    dest: path.join(HOME, '.config', 'opencode', 'skills', 'askprisma'),
    install(dest) {
      copyDirRecursive(SKILL_SRC, dest);
    },
  },
];

// ── main ─────────────────────────────────────────────────────────────────────

console.log('\nInstalling askprisma skill...\n');

let installed = 0;

for (const target of targets) {
  const toolDirExists = dirExists(path.dirname(path.dirname(target.dest)));
  const toolBinaryExists = binaryExists(target.binary);

  if (!toolDirExists && !toolBinaryExists) {
    console.log(`  ~ Skipped  ${target.tool} (not detected)`);
    continue;
  }

  try {
    mkdirp(target.dest);
    target.install(target.dest);
    console.log(`  ✓ Installed for ${target.tool} → ${target.dest}`);
    installed++;
  } catch (err) {
    console.error(`  ✗ Failed   ${target.tool}: ${err.message}`);
  }
}

console.log(
  `\naskprisma skill installed for ${installed} agent(s). Run /askprisma to get started.\n`
);
