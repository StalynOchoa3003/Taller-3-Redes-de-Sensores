FROM ros:jazzy-ros-base
RUN apt update && apt upgrade -y && apt install -y python3 python3-colcon-common-extensions python3-serial nano && rm -rf /var/lib/apt/lists/*
WORKDIR /root/ros2_ws
RUN mkdir -p src
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
ENTRYPOINT ["/ros_entrypoint.sh"]
CMD ["bash"]