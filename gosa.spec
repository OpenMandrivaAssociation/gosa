%define apacheuser apache
%define apachegroup apache

Summary:	Web Based LDAP Administration Program
Name:		gosa
Version:	2.8~git20230203.10abe45
Release:	1
License:	GPL
Group:		System/Configuration/Other
URL:		https://github.com/gosa-project/gosa-core
# https://snapshot.debian.org/file/d1f7fd037e9763cf86c9c5c611501ee8156b0208
Source0:	gosa-%{version}.tar.xz
Source1:	gosa.conf.mdv
Source2:	README.urpmi
Requires:	apache-mod_php
Requires:	apache-mod_socache_shmcb
Requires:	php-ldap
Requires:	php-imap
Requires:	php-mbstring
Requires:	php-mysql
Requires:	php-xml
Requires:	php-gd
Requires:	php-snmp
Requires:	php-iconv
Requires:	php-cups
Requires:	fping
Requires:	imagemagick
Requires:	smbldap-tools
BuildArch:	noarch

%description
GOsa is a combination of system-administrator and end-user web
interface, designed to handle LDAP based setups.
Provided is access to posix, shadow, samba, proxy, fax, and kerberos
accounts. It is able to manage the postfix/cyrus server combination
and can write user adapted sieve scripts.

2.8 adds a new default theme and template system, fixes PHP 7.4
deprecation warnings, and ships the writeexcel helper that used to be
a separate php_ole tarball.

Access GOsa at http://localhost/gosa/

%package schema
Group:		System/Configuration/Other
Summary:	Schema Definitions for the GOSA package
Requires:	openldap-servers
Requires:	openldap-clients

%description schema
Contains the Schema definition files for the GOSA admin package.

%prep
%setup -q
cp %{SOURCE2} .

%install
mkdir -p %{buildroot}%{_datadir}/%{name}

DIRS="ihtml plugins html include locale setup"
for i in $DIRS; do
	cp -a $i %{buildroot}%{_datadir}/%{name}/$i
done

find doc -type f -exec chmod a-x {} +

mkdir -p %{buildroot}%{_datadir}/%{name}/contrib
cp -a contrib/gosa.conf %{buildroot}%{_datadir}/%{name}/contrib

mkdir -p %{buildroot}/var/spool/gosa

mkdir -p %{buildroot}%{_sysconfdir}/%{name}
install -m 640 %{SOURCE1} %{buildroot}%{_sysconfdir}/%{name}/%{name}.conf
mkdir -p %{buildroot}%{_webappconfdir}

cat > %{buildroot}%{_webappconfdir}/%{name}.conf <<EOF
Alias /gosa %{_datadir}/%{name}/html

<Directory %{_datadir}/%{name}/html>
    Require host 127.0.0.1
    ErrorDocument 403 "Access denied per %{_webappconfdir}/%{name}.conf"
</Directory>
EOF

mkdir -p %{buildroot}%{_datadir}/openldap/schema/%{name}
cp -a contrib/openldap/*.schema %{buildroot}%{_datadir}/openldap/schema/%{name}/

cat > %{buildroot}%{_datadir}/openldap/schema/%{name}/%{name}-core.schema <<EOF
include %{_datadir}/openldap/schema/%{name}/gofax.schema
include %{_datadir}/openldap/schema/%{name}/gofon.schema
include %{_datadir}/openldap/schema/%{name}/gosystem.schema
include %{_datadir}/openldap/schema/%{name}/goserver.schema
include %{_datadir}/openldap/schema/%{name}/goto.schema
include %{_datadir}/openldap/schema/%{name}/gosa-samba3.schema
include %{_datadir}/openldap/schema/%{name}/goto-mime.schema
include %{_datadir}/openldap/schema/%{name}/sudo.schema
include %{_datadir}/openldap/schema/%{name}/trust.schema
EOF

cat > %{buildroot}%{_datadir}/openldap/schema/%{name}/example.ldif <<EOF
# Organization for Example Corporation
# load this ldif before gosa.ldif (for an empty opendap db)
dn: dc=example,dc=com
objectClass: dcObject
objectClass: organization
dc: example
o: Example Corporation
description: The Example Corporation

# Organizational Role for Directory Manager
dn: cn=Manager,dc=example,dc=com
objectClass: organizationalRole
cn: Manager
description: Directory Manager

dn: ou=Group,dc=example,dc=com
objectClass: organizationalUnit
ou: Group
description: Groups
EOF

cat > %{buildroot}%{_datadir}/openldap/schema/%{name}/%{name}.ldif <<EOF
dn: ou=groups,dc=example,dc=com
objectClass: organizationalUnit
ou: groups
description: Groups

dn: ou=people,dc=example,dc=com
objectClass: organizationalUnit
ou: people
description: Users

dn: cn=admin,ou=people,dc=example,dc=com
objectClass: person
objectClass: organizationalPerson
objectClass: inetOrgPerson
objectClass: gosaAccount
uid: admin
cn: admin
givenName: admin
sn: GOsa main administrator
sambaLMPassword: 10974C6EFC0AEE1917306D272A9441BB
sambaNTPassword: 38F3951141D0F71A039CFA9D1EC06378
userPassword:: dGVzdGVy

dn: cn=administrators,ou=groups,dc=example,dc=com
objectClass: gosaObject
objectClass: posixGroup
gosaSubtreeACL: :all
cn: administrators
gidNumber: 999
memberUid: admin
EOF

%post schema
grep -q "^include %{_datadir}/openldap/schema/%{name}/%{name}-core.schema" %{_sysconfdir}/openldap/schema/local.schema || echo "include %{_datadir}/openldap/schema/%{name}/%{name}-core.schema" >> %{_sysconfdir}/openldap/schema/local.schema

%postun schema
sed -i "\\|^include %{_datadir}/openldap/schema/%{name}/%{name}-core.schema|d" %{_sysconfdir}/openldap/schema/local.schema

%files
%doc AUTHORS README.md README.ldap README.safemode README.urpmi
%doc Changelog COPYING INSTALL FAQ.md doc/*
%config(noreplace) %{_webappconfdir}/%{name}.conf
%attr(0750, %{apacheuser}, %{apachegroup}) %dir /var/spool/%{name}
%{_datadir}/%{name}
%dir %{_sysconfdir}/%{name}
%attr(0640, root, %{apachegroup}) %config(noreplace) %{_sysconfdir}/%{name}/%{name}.conf

%files schema
%doc COPYING AUTHORS README.md README.urpmi
%dir %{_datadir}/openldap/schema/%{name}
%{_datadir}/openldap/schema/%{name}/*
