sa-box-jenkins
==============

Basic role for a ready to use Jenkins CI server installation, with set of optional bundled plugins, nginx reverse proxy and self-signed TLS.

Role installs a distro-tracked JDK (OpenJDK 21 family map), adds the
official Jenkins package repository (debian-stable / redhat-stable, current
`jenkins.io-2023.key` signing key), installs the `jenkins` package
(current LTS line — verified 2.580.3 on the package repos as of
2026-12-30; Alpine uses the distro community package), suppresses the
setup wizard, provisions the admin + extra users through the Jenkins
script console, installs the plugin set via the update-center HTTP API,
and (by default) puts Jenkins behind an nginx reverse proxy with a
self-signed certificate.

> **Version note**: the legacy role tracked the 2016-era Jenkins 2.x
> packaging (Java 8 / webupd8 era). The install stays repo-tracked
> (`package: name=jenkins` from the official Jenkins repositories); the
> `jenkins_min_version` default is the LTS floor asserted by the molecule
> verifier (`2.580.3` on deb/rpm paths, `2.440.3` on the Alpine
> distro-tracked package). Override if you track a different line.

Example of usage:

```YAML
- {
    role: "sa-box-jenkins"
  }
```


Dive into continious integration with Jenkins.
=============================================

## Background
Nowadays continious integration is the important part of the agile software development life cycle.
There is a number of tools on the market: Atlassian Bamboo, Jenkins, Jetbrains TeamCity.
In my opinion Jenkins has the most optimal product community and set of really useful plugins
that suits most of your software projects:  you can  build software, deploy software,  
websites, portals to various places, including AWS, DigitalOcean, bare metal servers
or to run unit tests. It can be integrated with communication tools of your choice, like Slack, HipChat or
email.

If you haven't had a chance to try Jenkins earlier, feel free to use tutorial below to start.

## Manual installation
In order to install Jenkins, we will need:
 - Unix system.  I would recommend debian based, like ubuntu server LTS
 - Java runtime environment installed. Current Jenkins LTS line runs on OpenJDK 17 or 21; this role installs a distro-tracked OpenJDK 21
 - Get base Jenkins setup
 - Install necessary plugins
 - Put behind web server.

 ### Install Java
 Easist way to install Java, is using apt-get package manager (the legacy webupd8 PPA is long dead; Oracle Java 8 is unsupported for modern Jenkins):
```
sudo apt-get install openjdk-21-jdk
```

### Get base Jenkins setup
You will need to execut series of the commands, namely: add jenkins signing key,
register jenkins apt sources, update package lists, and install Jenkins package.
```
sudo wget -O /usr/share/keyrings/jenkins-keyring.asc \
  https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key
echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] \
  https://pkg.jenkins.io/debian-stable binary/" | sudo tee \
  /etc/apt/sources.list.d/jenkins.list > /dev/null
sudo apt-get update
sudo apt-get install jenkins
```

By default, it will install base Jenkins setup, which is insecure. You will
need to go to the host were your Jenkins is installed, for example: http://jenkins-host:8080/.
Navigate to Manage Jenkins (on the left) and choose "Configure Global Security" item
on the page loaded.
![enable security](https://raw.githubusercontent.com/Voronenko/devops-jenkins-box-template/master/docs/enable_security.png)

Now look below on the Matrix based security (select it, if it is not selected previously),
and make sure Anonymous only has the Read right under the View group.
Click save at the bottom of the page. After the page load, you'll see a login form, simply ignore that,
go to the home page (like, for example, http://jenkins-host:8080/). You'll see this sign up form,
the first signed up account will be the administrator.

### Power of plugins.
Jenkins would not be so powerful without plugins. Usually I install next plugins by default:

- bitbucket
  BitBucket plugin is designed to offer integration between BitBucket and Jenkins. BitBucket offer a Jenkins hook, but this one just trigger a build for a specific job on commit, nothing more. BitBucket plugin, like GitHub plugin already did, use the POST hook payload to check which job has to get triggered based on changed repository/branch.
  Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/BitBucket+Plugin

- bitbucket-pullrequest-builder
This plugin builds pull requests from Bitbucket.org. Must have plugin, if you perfor QA deploy of each pull request submitted.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Bitbucket+pullrequest+builder+plugin

- build-pipeline-plugin
This plugin provides a Build Pipeline View of upstream and downstream connected jobs that typically form a build pipeline.  In addition, it offers the ability to define manual triggers for jobs that require intervention prior to execution, e.g. an approval process outside of Jenkins. Provides nice visualization of the pathes & flows.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Build+Pipeline+Plugin

- copyartifact
Adds a build step to copy artifacts from another project. The plugin lets you specify which build to copy artifacts from (e.g. the last successful/stable build, by build number, or by a build parameter). You can also control the copying process by filtering the files being copied, specifying a destination directory within the target project, etc
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/Copy+Artifact+Plugin
- credentials
Adds a build step to copy artifacts from another project. The plugin lets you specify which build to copy artifacts from (e.g. the last successful/stable build, by build number, or by a build parameter). You can also control the copying process by filtering the files being copied, specifying a destination directory within the target project, etc
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/Credentials+Plugin
- delivery-pipeline-plugin
Visualisation of Delivery/Build Pipelines, renders pipelines based on upstream/downstream jobs. When using Jenkins as a build server it is now possible with the Delivery Pipeline Plugin to visualise one or more Delivery Pipelines in the same view even in full screen
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Delivery+Pipeline+Plugin
- environment-script
Environment Script Plugin allows you to have a script run after SCM checkout, before the build. If the script fails (exit code isn't zero), the build is marked as failed.
Any output on standard out is parsed as environment variables that are applied to the build. It supports "override syntax" to append paths to PATH-like variables
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Environment+Script+Plugin
- git
Supports popular git version control system
- ghprb
This plugin builds pull requests in github. Must have, if your software development life cycle includes deploying pull requests
to PR environment to test.
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/GitHub+pull+request+builder+plugin
**Deprecated upstream (last release 2021) and dropped from the role defaults — use the maintained github-branch-source flow instead.**
- greenballs The most funny plugin - changes Jenkins to use green balls instead of blue for successful builds
 Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Green+Balls

- hipchat
This plugin allows your team to setup build notifications to be sent to HipChat rooms.To enable notifications add "HipChat Notifications" as a post-build step.
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/HipChat+Plugin
**HipChat the service is discontinued; plugin unmaintained since 2018 — dropped from the role defaults, use the Slack plugin.**
- junit
Allows JUnit-format test results to be published. Note: number of tools, including Karma, PhpUNIT & other tools allow to publish test results in a JUnit format. Thus this is must have plugin for unit test flows.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/JUnit+Plugin
- matrix-auth
Offers matrix-based security authorization strategies (global and per-project). Good, if you have shared build server across several teams,
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/Matrix+Authorization+Strategy+Plugin
- parameterized-trigger
This plugin lets you trigger new builds when your build has completed, with various ways of specifying parameters for the new build.
You can add multiple configurations: each has a list of projects to trigger, a condition for when to trigger them (based on the result of the current build), and a parameters section.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Parameterized+Trigger+Plugin
- rebuild
Plays nice the with previous one: this plug-in allows the user to rebuild a parametrized build without entering the parameters again.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Rebuild+Plugin
- ssh You can use the SSH Plugin to run shell commands on a remote machine via ssh
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/SSH+plugin
- s3 allows uploading artifacts to S3 with multiple options.
Plugin page:  https://wiki.jenkins-ci.org/display/JENKINS/S3+Plugin
- throttle-concurrents
This plugin allows for throttling the number of concurrent builds of a project running per node or globally.
Unfortunately, this is must have plugin for Node (0.10-0.12) projects with NPM  - two concurrent npm install will fail often.
Plugin page: https://wiki.jenkins-ci.org/display/JENKINS/Throttle+Concurrent+Builds+Plugin

Plugins are installed using Plugin manager on a Manage Jenkins Section.
![Plugins manager](https://raw.githubusercontent.com/Voronenko/devops-jenkins-box-template/master/docs/plugins-manager.png)


### Put behind web server
Usually I hide Jenkins behind nginx. Typical configuration looks like the one below
```
server {
  listen 443 ssl;
  server_name jenkins.vagrant.dev;

  ssl_certificate /etc/nginx/jenkins_selfsigned.crt;
  ssl_certificate_key /etc/nginx/jenkins_selfsigned.key;

  location / {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_redirect off;

    proxy_connect_timeout 150;
    proxy_send_timeout 100;
    proxy_read_timeout 100;
  }
  ...
}
```

## Automated installation
Do I install Jenkins manually each time? Of course not, I do it often for my customers.
With ansible, and sa-box-jenkins role new Jenkins installation can be deployed while you drink the coffee.

Let's prepare basic bootstrap project, that can be used by you in the future.
It includes following files:

- *bootstrap.sh* - installs ansible alongside with dependences.
- *init.sh* - initializes 3rd party dependencies
- *.projmodules* - fully compatible with .gitmodules git syntax,  specifies list of the dependencies
that will be used by the playbook.
In particular, it includes ansible- by default developer_recipes (repository with set of handy deployment recipes)
and ansible role called  *sa-box-bootstrap* responsible for box securing steps (assuming you plan to put Jenkins on a remote hosts).

```
[submodule "public/ansible_developer_recipes"]
	path = public/ansible_developer_recipes
	url = git@github.com:Voronenko/ansible-developer_recipes.git
[submodule "roles/sa-box-bootstrap"]
        path = roles/sa-box-bootstrap
        url = git@github.com:softasap/sa-box-bootstrap.git
[submodule "roles/sa-box-jenkins"]
        path = roles/sa-box-jenkins
        url = git@github.com:softasap/sa-box-jenkins.git
```
- *hosts* - list here the initial box credentials, that were provided to you for the server. Note: jenkins-bootstrap assumes, you have the fresh box with the root access only. If your box already secured, adjust credentials appropriately

UPDATE Sep 2016, ansible2 - now you need to split into to different inventory files, because different users are used:

hostsbootstrap:
```
[jenkins-bootstrap]
jenkins_bootstrap ansible_ssh_host=192.168.0.17 ansible_ssh_user=yourrootuser ansible_ssh_pass=yourpassword
```

hosts:
```
[jenkins]
jenkins ansible_ssh_host=192.168.0.17 ansible_ssh_user=jenkins
```


- *jenkins_vars.yml* - set here specific environment overrides, like your preferred deploy user name and keys.
- *jenkins_bootstrap.yml* - First step - box securing. Creates jenkins user, and secures the box using sa-box-bootstrap role.
[See more details](https://github.com/softasap/sa-box-bootstrap) about the sa-box-bootstrap role
In order, to override params for *sa-box-bootstrap* - pass the parameters like in example below.

```YAML
- hosts: all

  vars_files:
    - ./jenkins_vars.yml
  roles:
     - {
         role: "sa-box-bootstrap",
         root_dir: "{{playbook_dir}}/public/ansible_developer_recipes",
         deploy_user: "{{jenkins_user}}",
         deploy_user_authorized_keys: "{{jenkins_authorized_keys}}"
       }</pre>
- *jenkins.yml* provisioning script that configures jenkins with set of plugins and users.
- *jenkins_vars.yml* configuration options for jenkins deployment.
- *setup_jenkins.sh* shell script that invokes deployment in two steps: initial box bootstraping & jenkins setup
```
#!/bin/sh

ansible-playbook jenkins_bootstrap.yml --limit jenkins_bootstrap
ansible-playbook jenkins.yml --limit jenkins
```


## Configuration options for automated installation
You need to override:  
- jenkins_authorized_keys (this is list of the keys, that allow you to login to Jenkins box under jenkins)
- jenkins_domain - your agency domain
- jenkins_host - name of the jenkins host (Site will be binded to jenkins_host.jenkins_domain)
- jenkins_admin_password: SECURE PASSWORD

YOu can override:

```
- java_version - set (to any value) to trigger the distro JDK install branch; the package comes from the per-family map (OpenJDK 21 on Ubuntu/Debian/rocky, openjdk21-jre-headless on Alpine)

jenkins_version / jenkins_min_version - LTS floor asserted by tests (2.580.3 deb/rpm, 2.440.3 alpine)

jenkins_port: 8080

jenkins_user: jenkins
jenkins_authorized_keys:
  - "{{playbook_dir}}/components/files/ssh/vyacheslav.pub"

jenkins_domain: "vagrant.dev"
jenkins_host: "jenkins"

jenkins_admin_password: Flvby

java_version: 8
```

-jenkins_users list of users with passwords to create.  Deploy is required users. Admin is precreated.
Admin is used to manage instance, deploy is used to access the artifacts via deployment scripts.
If you won't override passwords, default one will be used (per role), which is not the best, for public deployments.
```
jenkins_admin_password: Flvby
jenkins_users:
  - {
    name: "deploy",
    password: "DeDeDeDeploy",
    email: "no-reply@localhost"
    }
```

- jenkins_plugins Your choice of plugins to install. By default:

```
jenkins_plugins:
  - bitbucket
  - blueocean
  - copyartifact
  - credentials
  - environment-script
  - git
  - junit
  - matrix-auth
  - matrix-project
  - parameterized-trigger
  - rebuild
  - ssh
  - slack
  - s3
  - throttle-concurrents
```

Dropped from the legacy defaults (unmaintained upstream, verified live on
plugins.jenkins.io 2026-12-30): `bitbucket-pullrequest-builder` (2019),
`ghprb` (2021), `hipchat` (2018, service discontinued), `modernstatus`
(2021). Add them back via the `jenkins_plugins` override if your build
flow still needs them.

Plugin installation is controlled by `jenkins_install_plugins` (default:
enabled everywhere except Alpine — the distro-tracked Alpine core cannot
load the current rolling update-center plugin set; see defaults/main.yml).

## Code in action

Code can be downloaded from repository [https://github.com/Voronenko/devops-jenkins-box-template](https://github.com/Voronenko/devops-jenkins-box-template)
In order to use it - fork it, adjust parameters to your needs, and use.

Running is as simple as
```
./setup_jenkins.sh
```

Welcome to the world of continious integration & deployment.



Development / testing
---------------------

Molecule tests run through the repository Poetry environment:

```bash
poetry install
make molecule-libvirt            # default scenario: ubuntu2404, debian13,
                                 # rocky9, alpine319 (libvirt/KVM, 4096MB VMs)
make molecule-docker             # docker scenario: ubuntu2404 + ubuntu2604
```

The default scenario verifies the full GOLD acceptance: package at/above
the LTS version floor, service active + enabled, Jenkins HTTP marker on
the jenkins port with admin-authenticated probes, every default plugin
visible via the pluginManager API, and Jenkins served through the nginx
reverse proxy with the self-signed certificate (cert validates against
itself + CN match) — all asserted across a jenkins service restart. The
docker scenario proves the same set minus the restart loop.

Usage with ansible galaxy workflow
----------------------------------

If you installed the sa-box-jenkins role using the command

`
   ansible-galaxy install softasap.sa-box-jenkins
`

the role will be available in the folder library/softasap.sa-box-jenkins
Please adjust the path accordingly.

```YAML

     - {
         role: "softasap.sa-box-jenkins"
       }

```


# History of changes

Migrat. 2026-12-30: role migrated to the current sa-A-sample boilerplate
(Poetry env, molecule libvirt + docker scenarios, FQCN). Dropped: the dead
Travis CI setup (`.travis.yml`, 20 per-distro `tests/Dockerfile.*` images,
`initctl_faker`/`setup` harness), the pipenv environment (replaced by
Poetry), the dead `templates/java/get_java.py.j2` Oracle-Java scraper
(unreferenced), and the legacy prudentia `box-example` flow (`.projmodules`,
`init.sh`, hardcoded host IPs/passwords — replaced by env-driven
`provision_box.sh` + galaxy `init_galaxy.sh`). The jenkins install logic
itself was upgraded, not removed: java family map (java 8 → distro-tracked
OpenJDK 21), package repos (2023 signing keys, signed-by), first-boot
wizard suppression, admin password hash patch, script-console user
provisioning, update-center plugin installs, nginx reverse proxy +
self-signed cert flow all remain. Jenkins default floor bumped from the
2016-era package (jenkins 2.7.x line) to the current LTS 2.580.3 line.
Also dropped: the legacy `option_install_java` knob — dead in the legacy
role (tasks always gated on `java_version is defined`, the knob was never
read). Java installation remains driven by `java_version`.

1.2.0

UPD may 2017: Experimental support for CENTOS-7, and potentially other compatible distributions.

1.1.0 

UPD sept 2016:  now installs Jenkins 2 by default. See `box-example` role folder to get example of standalone deployment script for your organization.



Copyright and license
---------------------


Code licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) or the [MIT License] (http://opensource.org/licenses/MIT).

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)
