#!/usr/bin/perl
# usage: timeout.pl SECONDS cmd args...  — runs cmd in its own process group; on timeout kills the whole group.
use strict; use warnings; use POSIX ":sys_wait_h";
my $secs = shift @ARGV;
my $pid = fork();
die "fork failed" unless defined $pid;
if ($pid == 0) { setpgrp(0, 0); exec @ARGV or die "exec failed: $!"; }
local $SIG{ALRM} = sub { kill 'TERM', -$pid; sleep 5; kill 'KILL', -$pid; print STDERR "timeout.pl: killed after ${secs}s: @ARGV\n"; exit 124; };
alarm $secs;
waitpid($pid, 0);
alarm 0;
exit($? >> 8);
