function _cachyos_untar --description 'Extract an archive from a file or stdin'
    if test "$argv[1]" = -
        # CachyOS ships bsdtar with libarchive. It can detect compression on stdin.
        command bsdtar -xvf $argv
    else
        tar -xvf $argv
    end
end
