import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_java_installed(host):
    java = host.file('/usr/bin/java')

    assert java.exists


def test_jenkins_user(host):
    assert host.user('jenkins').exists


def test_jenkins_config_files(host):
    # wizard-suppression config exists (family-specific path is exercised
    # in the ansible verifier; here just the home layout)
    assert host.file('/var/lib/jenkins').exists


def test_nginx_installed(host):
    assert host.file('/usr/sbin/nginx').exists
